# Gotchas

Traps that earlier changes hit. Check this page before you finish.

## Repository

- **Skills install one at a time.** A link from a skill to `../../docs/…` or
  to another skill fails validation. A backticked repository path such as
  `evals/…` inside a skill warns. Put what the skill needs in its own `references/`.
- **The validator only sees what `SKILL.md` names.** A reference file that
  `SKILL.md` never mentions is a warning, and the agent never loads it.
- **Brace paths are expanded.** `references/odoo-{19,20}-community.md` must
  resolve for every option.
- **`odoo_version` in outcome cases is a string.** Write `'20.0'`, not `20.0`.
  A missing `odoo_edition` means `community`, so Enterprise claims need it set.
- **`evals/results/` is gitignored.** Put durable summaries in `docs/EVALUATION-SUMMARY-*.md`.
- **Historical documents are records, not rules.** Release summaries in `docs/`
  describe the state at that release. See [repo-map.md](repo-map.md).
  For example, the "Runtime posture" paragraph in
  [../PHASE-3-SKILL-BOUNDARIES.md](../PHASE-3-SKILL-BOUNDARIES.md) predates the
  Odoo 17 to 20 mutation contract cells. The shared contract decides support.
- **Counts appear in several places.** These are `README.md`, `MANIFEST.md`,
  `CHANGELOG.md`, and this wiki. Recount from the tree instead of copying a number.
- **A server round trip proves the data, not the widget.** When a stored Odoo value looks
  wrong only after reload in the browser, a passing Python test that writes and reads the
  field shows the server is fine; it does not reproduce the client path. Check the RPC
  response in the browser (`read` / `web_search_read` payload) before blaming the server or
  writing a server fix. Source: a customer purchase order analytic header (Odoo 20 CE) that round-tripped
  correctly on a disposable DB while the widget showed blank. Unproven: the client cause.
- **Separate change types.** `AGENTS.md` asks for bug fixes, behavior changes,
  reference updates, evaluation changes, version support, and formatting in
  separate changes.

## Odoo 20

- `ir.model.access.csv` no longer loads. Use `security/ir.access.csv`.
- `_sql_constraints` disappears silently, with only a warning. Use `models.Constraint`.
- A manifest `license: MIT` is rejected on module update. Use a selection value such as `Other OSI approved licence`.
- `read_group` takes `(domain, groupby, aggregates)`. A legacy `fields` argument answers 422 over JSON-2.
- JSON-2 lives in the `rpc` addon at `/json/2/`, not in `web` at `/json/1/`.
- Non-admin users get 403 on technical models. Prove access with `fields_get` and a bounded business read.
- Only the runtime version endpoint shows the Enterprise suffix. The source `release.py` never does.
- OpenUpgrade 19→20 leaves wire transfer and COD providers without payment methods; checkout hides them. See the `odoo-version-upgrade` Odoo 20 reference.
- Owl `t-inherit` xpaths fail only in the browser; install, upgrade, and view validation all pass.
- `request.website`, `ir.config_parameter.get_param`, and raw `bytes` for binary fields are gone. Use `request.env.website`, typed getters, and `BinaryBytes`.
- OWL 3 has no `useState` or `useRef`, templates need `this.`, and bare `String()` or `JSON` in a template resolve to context names and fail at render. Install and tests pass; only the browser fails. See the `odoo-addon-development` Odoo 20 reference.
- `icon=` names outside the shipped Material Symbols subset render as broken glyphs.
- Removing a stored field drops its column at the end of the update, and its obsolete view can break other modules' view validation until then. Copy data and remove an owned leaf view in a `pre-migrate` script; test on an old-state copy.
- Odoo 20 cursors are REPEATABLE READ: an advisory lock does not refresh the snapshot. See `model-and-orm.md` in `odoo-addon-development`.
- Odoo 20.0: a lost race on a unique constraint is not retried; uncaught in a request, it normally becomes a `ValidationError` (exceptions: closed cursor, upload that cannot be rewound). A targeted `INSERT ... ON CONFLICT` against a committed row outside the snapshot raises a retryable `SerializationFailure` instead; a visible conflict follows the chosen action. Check the caller's retry policy. Same section; testing it is in `test-seams.md` of `odoo-testing`.

## Local Odoo environments

These apply when running fixtures against the local Odoo source trees. They are
outside the repository, under an `odoo-dev/environments/odoo<major><ce|ee>` workspace.

- Run with `env -u PYTHONPATH` so another tree's packages do not leak in.
- Package-installed trees use `venv/bin/odoo`. Others use `odoo/odoo-bin`. Some
  configs send output to a log file instead of the console, so read the log for test summaries.
- Use only disposable databases. Drop them afterwards, and never commit API keys from `evals/live/` runs.
