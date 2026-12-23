# Test Seams

Choose the narrowest seam that proves the public behavior. Add a broader seam
only for risk the narrow test cannot observe.

| Risk | Odoo 18 seam | Required assertion |
|---|---|---|
| ORM behavior, compute, constraint | `TransactionCase` | persisted value and rejected invalid input |
| Onchange/form behavior | `Form` from `odoo.tests` | user-visible onchange/default result |
| ACL or record rule | realistic user with `with_user` | allowed operation and `AccessError` denial |
| Multi-company | users/records in distinct companies | own-company success and cross-company denial |
| HTTP route | `HttpCase` | authentication, authorization, input, and response |
| JS component | QUnit in `web.assets_tests` | rendered behavior and failure state |
| Critical UI journey | tour via `HttpCase` | end-to-end business outcome |
| Cron | direct method call | batching, repeated-call idempotency, failure handling |
| Integration | adapter boundary with mocked remote | payload, retry, timeout, idempotency |
| Upgrade | representative pre-upgrade data | post-upgrade invariants and reconciliation |
| Query regression | `assertQueryCount` after warm-up | bounded query count for representative batch |
| Concurrent transactions | parallel committed transactions, see below | final invariant holds; every worker finishes |

Odoo 18 `TransactionCase` uses savepoints for methods and does not commit;
shared records belong in `setUpClass`. Ordinary addon test cases receive
`standard` and `at_install` tags. Reserve `post_install` for behavior that
needs the installed registry or HTTP/UI, and tag it explicitly. In Odoo 20.0 the
defaults are `standard` and `post_install` instead (`BaseCase.__init_subclass__` in
`odoo/tests/common.py`).

## Concurrent transactions (verified on Odoo 20.0 Community)

A `TransactionCase` runs in one uncommitted transaction, so it cannot show a
race. The rules under test are in the Concurrency section of
`odoo-addon-development/references/model-and-orm.md`.

Setup:

- These tests commit. Run them only on a disposable database created for the run,
  never on a shared, customer or production database, and drop it afterwards. Create
  it with a step that fails when the name already exists (`odoo-bin db init` without
  `--force`), and set up the automatic drop only after that step succeeded.
- Use unique keys per round. Register cleanup before starting workers if other
  tests share the database: rollback does not remove committed fixtures or
  worker-created records.
- Exclude the class from ordinary runs with its own tag, for example
  `@tagged("post_install", "-at_install", "-standard", "my_concurrency")`, and run
  that tag explicitly. Report it separately: a green default run did not include it.
- Install the addon first, then run the tag in a new process without `-i` or `-u`.
  An installation in the same process can leave a registry reload signalled.
  Do not overwrite `registry.registry_sequence` to silence it: that can hide a
  registry that really is out of date.
- Extend `BaseCase` and open real cursors with `Registry(get_db_name()).cursor()`,
  one per worker thread. Do not enter `HttpCase` or registry test mode, which
  route new cursors to the test's own transaction.
- The runner holds `Registry._lock`, so workers can hang while opening an
  environment. Replace it for the class with a scoped
  `patch.object(Registry, "_lock", DummyRLock())` (`odoo.tests.common`), as Odoo's
  own registry test mode does. Nothing else may load a registry or change modules
  meanwhile.
- Apply every `patch` once in the main thread, before the workers start and until
  they have ended. Overlapping `patch` calls on the same model method from several
  threads can restore in the wrong order and leave a mock behind, which then
  breaks unrelated tests intermittently. `mute_logger` counts as a patch: it
  changes the logger for the whole process, so leave it only after the check that
  no worker is alive.

Race:

- Let each worker run one query to fix its snapshot, then wait on a
  `threading.Barrier` with a timeout. Without it the workers may simply run one
  after another.
- Wrap only the job in `odoo.http.retrying.retrying` to test what a request does.
  Keep the barrier outside that callable: a retry would wait for workers that have
  already finished.
- Also run one controlled stale-snapshot transaction without the retry and assert
  the outcome the implementation should give, which proves the race was real:
  `SerializationFailure` for a guard row or an `ON CONFLICT` insert,
  `UniqueViolation` for a plain insert.
- Start the threads inside the `try` whose `finally` joins every thread already
  started. If a later `start()` fails, the earlier workers are still running.
- Abort the barrier when a worker fails, collect worker exceptions and raise them
  in the main thread: an exception in a thread does not fail the test by itself.
- Bound database waits as well as `join`. Run `SET LOCAL statement_timeout` at the
  start of every attempt, so inside the retried callable too: the rollback before a
  retry clears it.
- Give every `join` a timeout, in cleanup code too. It does not stop the thread, so
  fail the test, and do not restore patches or clean up fixtures while a worker is
  alive: leave them and let the run end. Give the whole test process a time limit
  from outside, so a stuck worker cannot hang the run.
- Repeat each race several rounds with new keys. Check what every worker returned,
  then assert the final committed state from a fresh transaction.

## Reading the result (verified on Odoo 20.0 Community)

- The summary line counts a test that starts and is then skipped, but omits the
  number of skips (`odoo/tests/result.py`). A skip in `setUpClass` can leave the whole
  class uncounted. Search the log for `skipped` and for the `Starting` line of each
  expected test before calling a run complete.
- `--test-tags=/my_addon` can also select tests of other modules: those marked
  `_cross_module`, such as the JavaScript unit suites of `web`
  (`odoo/tests/tag_selector.py`). Check the names of your own tests instead of a
  fixed total.

Verified official paths:

- `odoo/tests/common.py` — `TransactionCase`, `HttpCase`, `tagged`, default tags,
  and query-count support.
- `odoo/tests/form.py` — server-side form/onchange helper.
- `odoo/tests/tag_selector.py` — test-tag selection.
- `odoo/tests/shell.py` — separate at-install and post-install suites.

Fixture application:
the repository evaluation fixture `minimal-addon-18` (`ocloud_minimal_18/tests/test_minimal_item.py`)
uses `TransactionCase` for a constraint and realistic user access. A form,
HTTP, JS, or tour test would add no coverage for that fixture and is therefore
intentionally absent.
