# Model and ORM

## Odoo 18 CE evidence

Use the ORM as the transaction and authorization boundary. Verify unfamiliar
behavior in the target checkout rather than relying on cross-version memory.

- A model is registered through `models.Model` with `_name`, or extends an
  existing model with `_inherit`. Import every model module from `models/__init__.py`.
- Declare every input read by a stored or non-stored compute in `@api.depends`;
  compute over `self` as a recordset and assign the field for every record.
- Prefer recordset operations and batched `create`/`write` inputs. Search or
  browse outside loops; prefetch cannot rescue a new query issued per record.
- Use `@api.constrains` for invariants that require ORM values and SQL
  constraints for database-level invariants. Test both rejection and valid
  updates.
- ACLs grant model operations and record rules restrict records. Neither is a
  substitute for the other; exercise the operation as a non-superuser.
- For company-owned records, define `company_id`, use company-aware relational
  checks where appropriate, and add record rules plus cross-company tests.
  `_check_company_auto` and `check_company=True` check relational consistency;
  they do not create visibility rules.
- `sudo()` changes the security context. Keep any justified use narrow and
  restore the intended user before returning records or performing later work.
- Do not commit manually in business code. Let the request/test transaction own
  commit and rollback unless a documented framework boundary requires otherwise.

Verified official source paths in the Odoo 18 CE checkout:

- `odoo/models.py` and `odoo/fields.py` — recordsets, field descriptors,
  compute dependencies, relational fields, and company checks.
- `odoo/addons/base/models/ir_model.py` and
  `odoo/addons/base/models/ir_rule.py` — ACL and record-rule enforcement.
- `odoo/addons/test_new_api/tests/test_company_checks.py` — company-consistency
  and allowed-company behavior exercised by Odoo's own tests.

See the registered Odoo 18 developer documentation in the repository source registry (`odoo-18-developer`);
these notes are OCloud-authored paraphrases, not copied source.

## Concurrency (verified on Odoo 20.0)

Odoo 20 opens cursors at REPEATABLE READ (`odoo/sql_db.py`,
`ISOLATION_LEVEL_REPEATABLE_READ`); confirm the target version before relying
on the rules below.

- A transaction does not see rows another transaction commits after its first
  query. A guard that must see them, such as "a command for this record is
  already running", reads in a fresh cursor (`self.env.registry.cursor()`) with
  its own environment. That cursor sees committed state only, and must not depend
  on rows the outer transaction holds locked.
- For a simple uniqueness invariant prefer a unique constraint
  (`models.Constraint` or a partial unique index).
- A lost race on that constraint is not retried. A plain `INSERT` or ORM
  `create()` raises `UniqueViolation`. Uncaught, the HTTP retry layer converts it
  to a `ValidationError` when the cursor is still open and the request can be
  reset; with a closed cursor the original error escapes, and an upload that
  cannot be rewound raises `RuntimeError`. A `ValidationError` is right for user
  input.
- When losing should be invisible (allocators, ledgers, get-or-create) and the
  ORM cannot express it, consider `INSERT ... ON CONFLICT` on that key, on a table
  the addon owns. For a single-row insert the outcome depends on the conflicting row:
  - committed by another transaction but outside the snapshot:
    `SerializationFailure`, which the retry layer below does retry;
  - visible, or inserted by an earlier statement of the same transaction: the
    chosen action applies, without an error. `DO NOTHING` returns no row from
    `RETURNING`. `DO UPDATE` changes the existing row unless its optional `WHERE`
    condition is not met. In that case PostgreSQL locks the row without updating
    it, and `RETURNING` is empty too. Handle both empty results, and use `DO UPDATE`
    only when the change is correct, never just to provoke a retry.

  Deduplicate the keys before a multi-row `DO UPDATE`: the same key twice in one
  statement raises `CardinalityViolation`.

  Confirm that the caller retries the whole transaction. Document why SQL is
  needed, parameterize it, handle access, company rules, constraints, cache and
  computed fields explicitly, and test each outcome.
- `pg_advisory_xact_lock` only serializes: the waiting transaction keeps its old
  snapshot and can still insert a duplicate. When every contender updates the
  same existing guard row (for example a no-op `UPDATE ... SET write_date =
  write_date` on the target record) and rechecks its predicate afterwards, the
  second transaction fails with a serialization error once the first commits. A
  missing guard row protects nothing.
- The HTTP layer retries a request after a serialization failure when the
  request can be replayed (`odoo/http/retrying.py`, at most five attempts;
  non-rewindable uploads are not retried). Outside it (cron, shell, queue jobs)
  check the caller's retry policy and retry only replay-safe work. Never replay
  an irreversible external call.
- A record that must survive a later rollback or crash, such as an audit row
  before an irreversible external call, is written in a separately owned cursor
  context (`with self.env.registry.cursor() as cr:` commits it on success). It
  holds only that record, built from committed inputs. Never commit the request
  cursor.
- Before writing a test with threads, read "Concurrent transactions" in
  `odoo-testing/references/test-seams.md`. A runner that holds `Registry._lock` can
  block the workers before they reach the code under test. Follow its tagging and
  process-isolation rules as well.
- Prove it with two real cursors on committed fixtures, one holding its snapshot
  while the other commits, including a missing guard row. Unit tests inside the
  uncommitted test transaction cannot show it.
