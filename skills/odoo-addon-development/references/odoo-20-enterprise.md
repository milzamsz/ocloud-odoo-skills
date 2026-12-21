# Odoo 20.0 Enterprise

Use only after context discovery confirms Odoo 20.0 Enterprise.

## Verified Odoo 20 source facts (both editions)

Read-only inspection of the local Odoo 20.0 Community snapshot and the licensed
Enterprise archive (fingerprints in the repository evaluation fixtures
`version-matrix-20-community` and `version-matrix-20-enterprise`). Source
presence is not proof of installation, licensing, configuration, or runtime
behavior.

- The ORM is the `odoo/orm/` package (`models.py`, split field modules,
  `table_objects.py`). `_sql_constraints` is no longer supported; the registry
  logs a warning (`odoo/orm/model_classes.py`) and `base` declares
  `models.Constraint` objects instead.
- `odoo/http/` is a package (`dispatcher.py`, `routing_map.py`). Route type
  `json` is rewritten to `jsonrpc` by `odoo/upgrade_code/18.1-02-route-jsonrpc.py`.
- The JSON-2 model-method API is `/json/2/<model>/<method>` in the
  auto-installed `rpc` addon (`addons/rpc/controllers/json2.py`): `POST`,
  `auth='bearer'`, `bearer_scope='rpc'`, read-only detected per method. API keys
  are the bearer credential. The `web` addon's `/json/<path>` (`auth='user'`)
  and `/json/1/<path>` routes (`addons/web/controllers/json.py`) are the
  view-oriented variant, not the integration API.
- `base` views use `<list>` only; no `<tree>` architecture remains.
- Tests: `odoo/tests/form.py` and `Form` exported from `odoo.tests`, `tagged`,
  `HttpCase`. Hoot is the browser test library; QUnit is absent.
- Public JavaScript: the `Interaction` layer exists; the legacy public widget
  registry is absent.
- Operations: `odoo/modules/neutralize.py` plus per-module `data/neutralize.sql`
  files; `--workers` remains a server option.
- Reports: `ir_actions_report.py` keeps `_render_qweb_pdf` with wkhtmltopdf.
- `mail.template`, `base_automation`, and `ir.cron` are present.
- Access control: the `ir.model.access` model is gone; `ir.access`
  (`odoo/addons/base/models/ir_access.py`) is loaded from
  `security/ir.access.csv` with columns `id,name,model_id,group_id/id,operation,domain`,
  where `operation` is a subset of `crud` and `domain` optionally scopes the
  rule. `odoo/upgrade_code/19.4-00-ir-access.py` rewrites old CSVs.
- OWL is 3.0.0 (`addons/web/static/lib/owl/owl.js`); `odoo/upgrade_code/owl3-migration.py`
  is the upstream migration script. `18.1-00-sql-constraint.py` and
  `20.0-00-search-date-filters.py` rewrite constraints and search-view date
  filters.
- Executed evidence: the repository fixture `minimal-addon-20` installs and
  its tests pass on disposable Odoo 20 Community and Enterprise databases
  (see that fixture's README for the run record).
- Executed domain evidence: the repository fixture `domain-eval-20` installs
  and passes on disposable Odoo 20 Community and Enterprise databases, with
  one test per skill domain (its README maps tests to skills).
- `read_group`/`_read_group` take `(domain, groupby, aggregates)`; the old
  `(domain, fields, groupby)` order raises a granularity error.
- Manifest `license` must be an `ir.module.module` selection value; `MIT`
  installs but breaks module update, so declare `Other OSI approved licence`.
- JSON-2 `/json/2/<model>/<method>` is served by the auto-installed `rpc`
  addon (`auth='bearer'`, `bearer_scope='rpc'`, per-method read-only); the
  `web` addon's `/json/1/` route is the view-oriented variant.

## Skill-specific evidence

- Executed: `ir.access.csv` with a domain row, `models.Constraint`, `portal.mixin` inheritance on a custom model (`domain-eval-20`).
- Declare constraints with `models.Constraint`; a `_sql_constraints` attribute only logs a warning and is ignored.
- Use `type='jsonrpc'` for JSON routes; `<list>` views; Hoot for browser tests; `Interaction` for public JavaScript.
- Read `references/odoo-20.md` for the addon-shape notes.

## Backend UI and upgrade traps (executed on Odoo 20.0 Community)

Found while building a custom addon on Odoo 20.0 Community with the bundled OWL
3.0.0-alpha.50, each reproduced and fixed. Install and Python tests passed every
time; the failure showed only in the browser or when upgrading an existing
database. The source facts apply to both editions.

- OWL 3 exports no `useState`, `useRef` or `reactive`
  (`addons/web/static/lib/owl/owl.js`). Use `proxy()` for component state,
  `signal.ref()` for element refs (call it to get the element) and `useProps()`.
  Drop `static props`/`defaultProps`: native OWL 3 ignores them with a console
  warning, and Odoo's OWL 2 compatibility layer
  (`addons/web/static/src/owl2/owl3_compatibility_layer.js`) throws during
  construction when it wraps the component. Check the component in the target
  bundle.
- Templates use `this.` for component members (`t-on-click="this.refresh"`,
  `t-ref="this.mapRef"`, `t-out="this.state.count"`); `t-esc` is deprecated.
  In the default template context a bare identifier outside the compiler's
  reserved words (`Math`, `Array`, `Object`, `Date`, `RegExp`, `console`,
  `window`, …) resolves to a context name: `String(...)` becomes `ctx.String`
  and failed at render with `ctx.String is not a function`; `Number` and `JSON`
  fail the same way unless configured as globals. Convert values in the component.
- `icon=` names on stat buttons come from the Material Symbols font, shipped as a
  subset (`addons/web/static/src/libs/materialsymbols/*_subset.woff2`). A name
  outside the subset, such as `lock_clock`, renders as broken glyphs. Use a name
  core views already use and look at it in the browser.
- Removing a stored field: during the module cleanup at the end of the update,
  `ir.model.fields` removal drops the column of an eligible stored field on a
  regular table (`ir_model._drop_column`, `DROP COLUMN ... CASCADE`). Data that
  must survive is copied first, in a `pre-migrate` script, into an unmanaged
  column or table; verify it on a copy of a database in the old state.
- Removing the view that shows that field: the obsolete view stays until that
  cleanup, so depending on load order it is still combined into the parent form
  and validating another module's inherited view fails with
  `Field "..." does not exist`. Before removal check child views, XML ID
  ownership and module dependencies. When the obsolete view is a leaf owned by
  the module, delete it and its `ir.model.data` row in that module's
  `pre-migrate` script. Then test `-u` of every affected module on the old-state copy.

## Enterprise boundary (verified in the licensed archive)

`web_enterprise`, `account_accountant`, `account_reports`, `documents`,
`web_studio`, `sale_subscription`, `stock_enterprise`, `mrp_workorder`,
`pos_enterprise`, `quality_control`, `helpdesk`, `planning`, and `sign` are
present with `OEEL-1` manifests. `l10n_id_efaktur` is replaced by `l10n_id_efaktur_coretax`, which
ships in both editions. Enterprise evidence is licensed and read-only; never redistribute
proprietary source, and confirm installed modules on the target before relying
on any Enterprise application.

## Application rule

Apply the version-neutral workflow in `SKILL.md`. Odoo 20 support is
verified-experimental: source evidence plus two executed fixture addons on
disposable CE and EE databases (one representative flow per skill domain);
OCA 20.0 branches exist upstream but are
mostly unported; all six installable OCA 20 modules with tests pass on both
editions (see the `odoo-oca-development` references).
Differences not demonstrated by target evidence remain Unknown.
