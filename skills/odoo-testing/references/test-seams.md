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
needs the installed registry or HTTP/UI, and tag it explicitly.

## Concurrent transactions (verified on Odoo 20.0)

A `TransactionCase` runs in one uncommitted transaction, so it cannot show a
race. The rules under test are in the Concurrency section of
`odoo-addon-development/references/model-and-orm.md`.

- Commit the fixtures, so run on a disposable database only. Use unique keys per
  round rather than relying on rollback.
- Extend `BaseCase` and open real cursors with `Registry(get_db_name()).cursor()`,
  one per worker thread. Do not enter `HttpCase` or registry test mode, which
  route new cursors to the test's own transaction.
- Exclude the class from ordinary runs with its own tag, for example
  `@tagged("post_install", "-at_install", "-standard", "my_concurrency")`, and run
  that tag explicitly. Report it separately: a green default run did not include it.
- The runner holds `Registry._lock`, so workers can hang while opening an
  environment. Replace it for the class with `DummyRLock` from
  `odoo.tests.common`, as Odoo's own registry test mode does.
- If an installation in the same process signalled a registry reload, set
  `registry.registry_sequence` to the current value before starting workers.
- Let each worker run one query to fix its snapshot, then wait on a
  `threading.Barrier`. Without it the workers may simply run one after another.
- Wrap each job in `odoo.http.retrying.retrying` to test what a request does.
  Also test one stale-snapshot transaction without it and assert the
  `SerializationFailure`, which proves the race was real.
- Join with a timeout, fail if a thread is still alive, and collect worker
  exceptions: an exception in a thread does not fail the test by itself.
- Repeat each race several rounds and assert the final committed state.
- Apply `patch` once in the main thread, before the workers start and until they
  have joined. Overlapping `patch` calls on the same model method from several
  threads can restore in the wrong order and leave a mock behind, which then
  breaks unrelated tests intermittently.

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
