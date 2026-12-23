# Learning proposal: Odoo 20 lost unique races and threaded concurrency tests

Destination: `ocloud-odoo-skills`, `odoo-addon-development` and `odoo-testing`
Branch: `proposal/odoo20-concurrency-tests`
Author harness: Claude Code
Type: edit existing skills
Status: revised after review round 2; see the review record

## Observed problem

- The existing guidance prefers a unique constraint, but does not say that the
  loser of a race gets a `ValidationError` instead of a retry. A number allocator
  needed the loser to retry invisibly.
- The existing guidance asks for proof with real cursors, but not how. Worker
  threads hung on the registry lock, and a third-party test that patches a model
  method from several threads made unrelated tests fail intermittently.

## Reusable rule

- `skills/odoo-addon-development/references/model-and-orm.md`, section Concurrency.
- `skills/odoo-testing/references/test-seams.md`, section Concurrent transactions.

## Applies when / does not apply when

Applies to Odoo 20.0 code where parallel transactions compete for the same key:
allocators, ledgers, get-or-create. Does not apply to uniqueness of user input,
where the `ValidationError` is the wanted result. Not checked on Odoo 17 to 19.

## Evidence

- Source, Odoo 20.0 Community: `odoo/http/retrying.py` (`IntegrityError` becomes
  `ValidationError`), `odoo/sql_db.py` (`PG_CONCURRENCY_EXCEPTIONS_TO_RETRY`: lock
  not available, serialization failure, deadlock), `odoo/tests/common.py`
  (`DummyRLock`, registry test mode).
- PostgreSQL 17, two REPEATABLE READ transactions inserting the same key, with
  the winner committing before or during the loser's insert. Same result both ways:

  | Loser's statement | Error |
  |---|---|
  | plain `INSERT` | `UniqueViolation` |
  | `ON CONFLICT DO NOTHING` | `SerializationFailure` |
  | `ON CONFLICT DO UPDATE` | `SerializationFailure` |

  When the conflicting row is visible or was inserted by the same transaction,
  neither form fails: `DO NOTHING RETURNING` gives no row and `DO UPDATE` changes
  the existing row.

- The test pattern runs in a custom numbering addon on Odoo 20.0 Community:
  `0 failed, 0 error(s) of 10 tests`.
  That run installed the addon in the same process and aligned `registry_sequence`
  by hand. The review showed that this can hide a stale registry, so the text
  recommends a separate process instead (`odoo/service/server.py` runs post-install
  tests of installed modules without an update).
- That variant was then run: addon installed first, then the tag in a new process
  without `-i` or `-u` and without touching `registry_sequence`:
  `0 failed, 0 error(s) of 9 tests`, no registry reload in the log. The tenth test
  of the first run belongs to a second addon and was not repeated.
- Two overlapping `patch.object` calls stopped in start order leave a `MagicMock`
  on the class (reproduced in plain Python).

Limit: the lesson comes from one piece of work. It is proposed because it fills a
gap in existing guidance, not because it was seen in several projects.

## Duplicates checked

`skills/`, `docs/` and `docs/wiki/` searched for concurrency, serialization,
retry and cursor guidance. The Concurrency section and one gotcha exist and are
extended here. No threaded test guidance was found.

## Review request

Reviewer: a different harness (Codex). Check correctness against Odoo 20 source,
safety of the raw SQL advice, duplication and portability. Milzam approves the merge.

## Review record

- Round 1, Codex, commit `eaa2e2a`: changes required (0 blocker, 3 major, 3 minor).
  All six were checked and accepted: `ON CONFLICT` claim too broad, manual
  `registry_sequence` change, barrier inside a retried callable, `IntegrityError`
  conversion too absolute, cleanup of committed fixtures, missing outcome cases.
- Round 2, Codex, commit `7f4e775`: changes required (0 blocker, 1 major, 4 minor).
  All five were accepted: statement timeout lost on retry, wiki wording, multi-row
  `DO UPDATE`, expected error per strategy, allocator invariant in the outcome case.
  Checked on PostgreSQL 17: `SET LOCAL` is cleared by rollback, and a repeated key in
  one `DO UPDATE` statement raises `CardinalityViolation`.
