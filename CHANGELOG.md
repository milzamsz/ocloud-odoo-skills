# Changelog

All notable changes to this repository will be documented here.

The format follows Keep a Changelog principles and the project uses semantic versioning.

## [Unreleased]

### Changed

- `odoo-user-guides` 0.4.0: the staff changelog leaves out cosmetic and unused items, a translated guide gets addresses in its own language with generated redirects, and the guide is linked from the profile menu in Odoo. Two trigger prompts added.
- `odoo-user-guides` 0.3.0: pictures in an article open large in a modal (native `<dialog>`, keyboard, readable width on a phone), with a check. From a customer guide on Odoo 18.0 where full-screen pictures were too small in the article and the owner asked for it.
- `odoo-user-guides` 0.2.0: a changelog page for staff, and branding (logo variant for the dark theme, neutral dark theme, contrast check on both). From a customer guide where staff changes had no page, the black logo was unreadable on dark, and the owner found a navy dark theme tiring. Two trigger prompts added.
- `odoo-testing` 1.1.4 and `odoo-addon-development` 1.1.5, after the rerun of the two concurrency outcome cases: protect thread start, confirm that the run created the database before dropping it, skipped and cross-module tests in the Odoo 20.0 result, and the exact reason workers can block.
- `odoo-addon-development` 1.1.4 and `odoo-testing` 1.1.3, after the first run of the two concurrency outcome cases: pointer from the ORM concurrency rules to the threaded test rules, Odoo 20.0 default test tags, `join` timeouts in cleanup and `mute_logger` as a patch. The unique-race case now asks for empty `RETURNING` handling only for the conflict action the design uses.
- `odoo-addon-development` 1.1.3: when an `IntegrityError` does not become a `ValidationError`, and the empty `RETURNING` of `ON CONFLICT DO UPDATE ... WHERE` (two minor review findings of #17).
- `odoo-addon-development` 1.1.2 and `odoo-testing` 1.1.2 (proposal): a lost race on a unique constraint is not retried, and when a targeted `INSERT ... ON CONFLICT` makes it retryable; how to write a threaded test with real committed transactions on Odoo 20.0 Community. Wiki gotcha and two outcome cases added.
- `odoo-addon-development` 1.1.1: Odoo 20 reference adds executed traps (OWL 3 API and template globals, the Material Symbols icon subset, field and view removal during upgrade); `model-and-orm.md` adds REPEATABLE READ concurrency rules (fresh cursor for cross-transaction guards, row update instead of an advisory lock, committed audit rows). From a custom fleet addon on Odoo 20.0 Community, each reproduced and fixed.
- `odoo-integration-design` 0.2.0: step 6 adds a single-sender design for high-risk external commands without idempotency (exclusive pending claim per target with a recheck, claim and audit in a separately owned transaction, ambiguous outcomes stay pending until reconciled, no cron, bulk action or automatic retry, concurrency and replay tests). An evaluation case for it is a follow-up change.
- Wiki gotchas: the four Odoo 20 traps above.
- `odoo-bank-statement-tieout` 0.1.3: adds `scripts/tieout_check.py`, a read-only, deterministic checker over the normalized CSV evidence (status counts, matching, roll-forward and cross-checks), because OMP runtime tests showed status counts varying between runs.
- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- `odoo-bank-statement-tieout`: compute counts, sums and balances with code and cross-check them before reporting (an OMP runtime test on the synthetic fixture got the posted total and status counts wrong by hand).

### Added

- New experimental skill `odoo-user-guides` (0.1.0, advisory, version-independent): the staff guide of a customer's Odoo as a documentation site. Procedure from two customer guides on Odoo 20.0 Community: extend what exists, compare text with production, section maps from the articles, scripted screenshots numbered like the steps, access and publishing checks. One outcome case and 19 trigger prompts; corrected after an independent review; no model run yet.
- New experimental skill `odoo-bank-statement-tieout` (0.1.0, read-only, version-independent;
  schema notes checked on Odoo 20.0 Community with 17-19 differences named). It maps every bank
  statement line to the Odoo transaction behind it, runs three separate check groups (map = Odoo,
  bank account roll-forward, two-way Odoo = bank files with ambiguous matches), builds a bilingual
  decision workbook, and writes correction proposals with journal impact and approvals. Executing
  a correction is a separate procedure (`odoo-deployment-operations`), never this skill.
  - References: tie-out method, classification rules, schema notes, workbook layout, correction proposals.
  - English and Indonesian how-to text, a synthetic fixture (`evals/fixtures/bank-tieout-synthetic/`),
    a synthetic example report, 21 trigger cases and ten outcome cases. Added to the `odoo-accounting` bundle.
  - Proposal and phases: `docs/proposals/odoo-bank-statement-tieout-PLAN.md`.

### Changed

- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- `odoo-process-flowchart` 0.2.0: a show/hide chapter Index ("☰ Index" button or the I key,
  grouped by section, current chapter marked, state remembered, `labels.index`); an optional
  `home: {href, label}` header link for several maps published behind one homepage; the ▶
  video button now appears only when `media.js` sets `_video`. `references/publishing.md`
  covers a multi-map site and project setup with a private object-storage binding.

- Odoo 20 lessons from an 18 Enterprise → 19 → 20 Community upgrade rehearsal and a
  theme + shop build on the result (reference updates only):
  `odoo-version-upgrade` 1.1.1 (reserved `studio_customization` name, dropped selection
  values, provider-owned payment methods lost for wire transfer and COD, source-less module
  records, browser-only Owl xpath failures, script naming order, detached runs,
  `dropdb --force`, rehearsal gates); `odoo-website-portal` 0.1.1 (theme copy mechanics,
  post-copy hook, homepage shadowing, cached domain and assets, libsass limits, native
  `website_sale` pack units, ask-for-price, tag filter, carrier price and COD flag,
  payment method deduplication); `odoo-testing` 1.1.1 (`HttpCase` on a multi-database
  test server). Wiki gotchas updated.

### Changed

- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- `odoo-bank-statement-tieout`: compute counts, sums and balances with code and cross-check them before reporting (an OMP runtime test on the synthetic fixture got the posted total and status counts wrong by hand).

### Added

- New experimental skill `odoo-process-flowchart` (0.1.0, read-only, version-independent).
  It maps an agreed Odoo process as an interactive swimlane page: roles as lanes, numbered
  steps with menu paths, automatic checks, exception cases with Problem / Sign in Odoo /
  Fix / Result panels, breadcrumb and chapter bar, and optional screenshot and video per
  chapter. The page follows the OS light/dark setting and has a toggle that remembers the
  choice. It also exports one 1920×1080 PNG per chapter and theme (`png/light`, `png/dark`)
  for videos and slides.
  - `scripts/build.mjs` validates `process.json` (unknown nodes, duplicate chapters,
    nodes outside lanes) and builds the page.
  - `scripts/shoot.mjs --check --export` rejects overlapping shapes, labels wider than
    their box, and cut-off panel text, then exports PNGs and `markers.json`.
  - Generic example, schema and publishing references, 20 trigger cases, one outcome
    case, and `tests/test_process_flowchart.py`. Added to the `odoo-platform` bundle.

- New experimental skill `odoo-dynamic-dashboard` (0.1.0, advisory, Odoo 20.0 Community):
  turns a business question into reviewed data XML for the NexGen
  `dynamic_dashboard_ai_nexgen` addon (ORM, SQL, and count-KPI items on a fixed
  12-column grid), with references, an output template, and the deterministic
  `validate_dashboard_xml.py` validator and tests. A synthetic fixture installed on a
  disposable Odoo 20 Community database; every item computed without error. Records
  the addon's sum/average KPI `read_group` defect on Odoo 20 and routes around it.
  Adds source `nexgen-dynamic-dashboard-20`, 20 trigger cases, and one outcome case.

- AI wiki in `docs/wiki/` (index, repository map, skill anatomy, skill catalog,
  version matrix, evaluations, live integration, workflows, glossary, gotchas),
  with `llms.txt` and `CLAUDE.md` entry points. `make validate` now fails on a
  broken wiki or `llms.txt` link and on a skill missing from the wiki catalog.

- Closed the whole-second optimistic-lock gap for `update_allowed_draft_fields.v1`:
  helper `oc_mcp_mutation` 1.1.0 (milzamsz/odoo-rust-mcp#16) exposes a
  full-precision `oc_mcp_write_version` token and compares at microsecond
  precision, tested on Odoo 17 to 20 Community and Enterprise; the skill's
  capability reference now binds that token.
- Recorded that the Odoo 20 runtime and contract changes are merged
  (milzamsz/odoo-rust-mcp#15, milzamsz/odoo-rust-mcp-agent#1), including the
  hermetic smoke and HTTP transport tests and the `double_must_use` Clippy
  allowance that let runtime CI pass on all three platforms.
- Extended every version-claiming skill (23 of 24) to Odoo 20.0 Community and
  Enterprise as verified-experimental: a `20.0-enterprise` matrix cell backed by
  the licensed local archive (`odoo-20-ee-local-evidence`), a fingerprinted
  Enterprise fixture, an OpenUpgrade 20 snapshot source, per-skill
  `odoo-20-{community,enterprise}.md` references with source-verified facts
  (`odoo/orm` package and `models.Constraint`, `jsonrpc` routes, bearer JSON-2
  API, Hoot-only tests, `Interaction` public JavaScript, Enterprise module
  markers, `l10n_id_efaktur` replaced by `l10n_id_efaktur_coretax`), and 48 new outcome cases. OCA 20 beyond
  OpenUpgrade and `odoo-live-mutation` remain unclaimed.
- Ran the `odoo-live-mutation` five-capability matrix on disposable Odoo 20
  Community and Enterprise databases (JSON-2/API key): capabilities, replay,
  stale-update conflict, boundary suite, and no-sales denial pass in both cells.
  Fixed the two Odoo 20 blockers and the two runtime robustness gaps (receipt
  preflight before the write, `denied` for Odoo access errors) in sibling pull
  requests milzamsz/odoo-rust-mcp#15 and milzamsz/odoo-rust-mcp-agent#1, recorded the addendum in
  `docs/CROSS-REPO-MUTATION-BASELINE.md`, and let the capability validator
  accept the Odoo 20 cell pair as an all-or-nothing optional group.
- Executed every version-claiming skill against running Odoo 20 Community and
  Enterprise servers (46 live cases, read-only logging JSON-2 proxy in
  `evals/live/`): 46 of 46 pass. Corrected the facts the live runs surfaced:
  the JSON-2 route (`/json/2/` in the `rpc` addon, not `/json/1/`),
  `stock.reference` replacing procurement groups, `tax_ids` on purchase lines,
  removed `po_lead`, `l10n_id_efaktur_coretax` in both editions, non-admin
  configuration denials, the runtime Enterprise version suffix, and the DBML
  converter's fixed relation marker.
- Regraded all 46 Odoo 20 outcome artifacts with an independent second
  grader (different model, no access to the first pass) including a per-artifact
  fact check against fixture source: 46 of 46 pass, both passes agree.
- Registered the OCA server-tools 20.0 branch (`oca-server-tools-20`), corrected
  the references that said no OCA 20.0 branches existed, and installed and
  tested every installable OCA 20 module with tests across eleven OCA
  repositories (six modules, 60 tests) on fresh Odoo 20 Community and
  Enterprise databases.
- Recorded the maintainer's human review (pass, 2026-10-25) of the Odoo 20
  evidence set and promoted the `20.0-community` and `20.0-enterprise` matrix
  cells to stable.
- Added multi-company isolation and multi-currency invoice tests to the
  `domain-eval-20` fixture and ran the whole suite from a fresh install on both
  Odoo 20 editions (19 tests, zero failures each), superseding the earlier
  `-u` reruns.
- Served the fixture database from disposable Odoo 20 Community and
  Enterprise servers and exercised the live skills over the JSON-2 API with an
  `rpc`-scoped key: version and edition probes, `fields_get` metadata, bounded
  reads, record-rule scoping, 401 without a key, and DBML conversion of live
  metadata. Recorded in the live skills' Odoo 20 references that `ir.model` and
  `ir.model.fields` reads need the Access Rights group, `check_access` is
  private remotely, and legacy `read_group` kwargs are rejected.
- Ran the repository outcome evaluation for every version-claiming skill on
  both Odoo 20 cells (46 cases, fresh executor sessions, separate graders):
  46 of 46 pass, recorded in `docs/EVALUATION-SUMMARY-ODOO-20.md`; human review
  remains pending. Fixed defects the runs surfaced: the live-read and
  live-context 20 references named `/json/1/` for bounded reads, the accounting
  skill tied Enterprise evidence to Odoo 18 source, and two case wordings.
- Added the installable `domain-eval-20` fixture whose Odoo tests exercise one
  flow per skill domain (sales, purchase, inventory, accounting, Indonesian
  chart, POS, manufacturing, report rendering, portal, access control, metadata
  reads, automation, JSON-2 bearer API over HTTP) and executed it on disposable
  Odoo 20 Community and Enterprise databases, then neutralized and dropped them.
  Recorded the surfaced facts (`read_group` argument order, `MIT` rejected as a
  manifest license on update, JSON-2 served by the `rpc` addon, `upgrade_code`
  rewriter behavior) in every Odoo 20 reference with per-skill executed lines,
  and added 46 executable outcome cases.
- Added the installable `minimal-addon-20` fixture (`ir.access.csv`,
  `models.Constraint`) and executed it with its tests on disposable Odoo 20
  Community and Enterprise databases; recorded that `ir.model.access` is
  replaced by `ir.access` on 20 and that OWL is 3.0.0, in every Odoo 20
  reference, the security ACL reference, and four executable outcome cases.
- Added experimental `odoo-website-portal` (Odoo 17/18/19 Community and Enterprise)
  with a source-verified portal access pattern, website patterns, per-cell
  references naming the public JavaScript layer of each tree, a clean-room
  portal fixture, 8/8 triggers, and ten outcome cases.
- Added `references/restore-neutralization.md` to `odoo-deployment-operations`,
  `references/report-regression.md` to `odoo-reporting`, an OpenUpgrade retry
  discipline section to `odoo-version-upgrade`, and a verified Odoo 19 migration
  reference (Interaction layer, Hoot, RPC surface).
- Added a `code-trace-report.md` output template plus use-when, verification,
  and escalation sections to `odoo-code-tracing`, and placed it in the
  `odoo-review` bundle.
- Added closed evidence cells (`path:line`, `NOT FOUND`, `UNCERTAIN`,
  `AMBIGUOUS`) and a no-default version rule to `odoo-context-discovery`; a
  `_sudo` binding rule and attacker/entry-point/missing-control finding fields
  to `odoo-security-audit`.
- Added validator rules: description must start with "Use this skill when",
  `metadata.status`/`metadata.risk` enums, brace-expanded backtick reference
  paths must exist, packaged files never loaded by `SKILL.md` warn, secret
  literals in skill files fail, and repository paths that break single-skill
  installs warn. Covered by `tests/test_validator_rules.py`.
- Added `.claude-plugin/plugin.json` and `marketplace.json` so the checkout
  installs as a Claude Code plugin; documented the project-level install path.
- Registered `unclecatvn-agent-skills`, `atakhadiviom-odoo-skill`, and
  `19prince-claude-odoo-builder` as inspiration-only sources and recorded the
  four-repository review in `docs/THIRD-PARTY-COVERAGE.md`; no upstream text or
  scripts were copied.
- Added experimental `odoo-code-tracing` for evidence-bounded call-chain tracing across Odoo 18/19/20 Community, with version-specific references, synthetic outcome fixtures, and an upstream skills coverage review; 19/20 claims remain experimental and no upstream content was copied.

- Added experimental `odoo-data-model-diagram` with bounded source/live model
  evidence, logical DBML generation, drawDB parser verification, clean-room
  fixtures, six-cell version coverage, and no physical-schema or live-write claims.
  Its live workflow names an explicit `odoo-rust-mcp` metadata allowlist
  (`odoo_list_models`, `odoo_get_model_metadata`, `odoo_check_access` with
  `operation=read`) and an explicit denylist that excludes record reads, counts,
  generic execution, reports, workflow, cleanup, and mutation tools.
- Froze the four-repository mutation-alignment baseline, manifest hashes, existing
  owner changes, test gates, and exact supported/blocked starting posture.
- Added capability-local mutation references for CRM lead, quotation, vendor-bill
  draft, atomic allowed-field update, and bank suspense import plus a cross-repo
  capability contract validator and shared five-capability evaluation fixture.
- Added a six-cell Odoo 17/18/19 Community/Enterprise support matrix,
  licensed-source-safe evidence registry, 121 exact version/edition skill
  references, six matrix fixtures, and 102 matrix outcome scenarios.
- Added repository validation that rejects unsupported skill metadata claims
  unless matrix, source, reference, fixture, and outcome evidence agree.
- Added a complete local Odoo 17 Community environment and verified core
  module/edition markers across all six development environments.
- Added Phase 3 controlled-live scaffolding: skill boundaries, cross-repo
  interface contract, risk classification, plugin-skill migration policy,
  private overlay guidance/template, and a foundation-only `odoo-live` bundle.
- Added experimental `odoo-live-context`, `odoo-live-read`, and
  `odoo-live-mutation` skills with synthetic fixtures, trigger datasets,
  outcome cases, and the completed live bundle.
- Hardened the sibling plugin/MCP capability path for cross-instance guard
  scoping, prefixed-tool auditing, multi-candidate duplicate conflicts,
  returned-record verification failures, approval evidence metadata, and
  crash-durable approval storage.
- Added ten experimental Odoo 18 Community domain skills for Sales, Purchase,
  Inventory, Accounting, Indonesian accounting, integration design, reporting,
  POS, Manufacturing, and deployment operations.
- Added Phase 2 skill boundaries, three domain bundles, output templates,
  Odoo 18 references, clean-room fixtures, trigger datasets, and outcome cases.
- Registered Odoo 18 functional application and Indonesian localization source
  references without redistributing Odoo or Enterprise code.
- Recorded automated Phase 2 evaluation evidence and the remaining human,
  regression, and clean-profile gates for a future `v1.1.0` promotion.

### Changed

- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- Corrected the Hermes tap identifier to `milzamsz/ocloud-odoo-skills` in the
  README and Hermes integration guide; refreshed `MANIFEST.md` counts (24
  skills, 24 trigger datasets, 146 outcome cases, Odoo 20 Community cell).
- Removed the contradiction between "read exactly one version reference" and
  an unconditional Odoo 18 Community read in eight skills; the 18 Community
  file is now described as the executed baseline. Wired the previously
  unreachable `odoo-{17,18,19}.md` notes into `odoo-addon-development` and
  `odoo-version-upgrade`; removed the unclaimed Odoo 16 placeholder and the
  stale `odoo-18-community.md` claim file from `odoo-live-mutation`.
- Named Hoot as the Odoo 18+ browser test runner in `odoo-testing` and the
  public JavaScript layer per version in `odoo-addon-development`.
- Rephrased repository fixture mentions inside skill references so single-skill
  installs no longer point at paths that are not shipped.
- Bumped `odoo-context-discovery`, `odoo-addon-development`,
  `odoo-security-audit`, `odoo-testing`, and `odoo-version-upgrade` to 1.1.0 and
  `odoo-code-tracing`, `odoo-deployment-operations`, and `odoo-reporting` to
  0.2.0 for the body changes above.
- Replaced the draft-update blocker with an atomic Odoo-side conditional update and recorded development/staging matrix evidence for all six Odoo 17/18/19 Community/Enterprise cells; production remains read-only.
- Bound final mutation execution to the signed `odoo_execute_capability`
  runtime envelope.
- Updated `odoo-live-mutation` to `0.2.0`, removed its unsupported Odoo 18
  Community metadata claim, required exact support-cell/schema/evidence/review
  gates, normalized receipts, and accounting-suspense classification.
- Expanded all Phase 1 and Phase 2 skills plus Phase 3 live context/read to
  Odoo 17/18/19 Community and Enterprise verified-experimental coverage.
  `odoo-live-mutation` remains blocked for every support cell pending evidence.
- Extended the tap manifest, README, and package manifest for experimental
  Phase 2 distribution while retaining the Phase 1 stable baseline.
- Documented a drift-confirmation procedure in the `odoo-data-model-diagram`
  evidence reference: positive-control checks before reporting a missing
  dependency, the `AbstractModel` registry trap, and pinning a deployed revision
  with independent field-presence and wording markers. Reference-only; no
  behaviour or output change.

### Fixed

- `docs/VERSION-EVIDENCE.md` named `/json/1/` as the Odoo 20 JSON-2 API; it is
  `/json/2/<model>/<method>` in the `rpc` addon.
- Phase 3 review: aligned `create_crm_lead_draft.v1` skill/fixture field names
  with the closed runtime schema; clarified metadata vs business-read ownership
  in risk classification; narrowed plugin-local CRM routing notes.
- Corrected Hermes tap identifiers in the experimental 0.5.0 release notes to
  `milzamsz/ocloud-odoo-skills`.
- Phase 2 audit: aligned boundary artifact names, corrected
  `odoo-deployment-operations` risk metadata to `read-only`, and grounded
  Sales/Purchase/Inventory/POS/Manufacturing/Indonesia references in verified
  CE bridge modules and packaging boundaries without claiming statutory or
  Enterprise support.

## [1.0.0] - 2026-07-20

### Changed

- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- Promoted all eight Phase 1 skills to stable with an Odoo 18 Community
  evidence baseline; Odoo 17/19 and Enterprise remain advisory.
- Strengthened context evidence, OCA contribution, and 17 → 18 upgrade
  reference contracts from release-review findings.

### Changed

- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- `odoo-bank-statement-tieout`: compute counts, sums and balances with code and cross-check them before reporting (an OMP runtime test on the synthetic fixture got the posted total and status counts wrong by hand).

### Added

- Named maintainer approval and stable release evidence.
- Three independent clean-session regression reviews across all eight skills.

## [0.5.1] - 2026-07-19

### Fixed

- Rephrased context-discovery repository-guidance examples so Hermes' community
  skill scanner does not misclassify read-only instruction discovery as
  persistence behavior.

## [0.5.0] - 2026-07-19

### Changed

- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- `odoo-bank-statement-tieout`: compute counts, sums and balances with code and cross-check them before reporting (an OMP runtime test on the synthetic fixture got the posted total and status counts wrong by hand).

### Added

- Root MIT License covering original OCloud-authored repository content.
- Comprehensive development documentation.
- Phase 1 skill scaffolds.
- Hermes bundle definitions.
- Source governance and version matrix.
- Structural validation and evaluation scaffolding.
- Frozen output templates and documented non-overlapping boundaries for all
  eight Phase 1 skills.
- Community-like and Enterprise-dependent clean-room metadata fixtures.
- OCloud-authored installable Odoo 18 Community minimal-addon fixture with a
  manifest, model, ACL, list/form views, and transactional Odoo tests.
- Addon-development and testing outcome cases with explicit runtime evidence
  requirements and prohibited shortcuts.

### Changed

- `odoo-bank-statement-tieout` 0.1.2: the line status describes the Odoo side only; bank-file presence stays in its own column (an OMP runtime test classified reconciled lines missing from the bank file as Review).
- Deepened `odoo-context-discovery` with evidence rules observed from the
  read-only `erp-ocloud` and `erp-ca` layouts, an ambiguous near-miss fixture,
  8 positive/8 negative triggers, and stricter outcome evidence.
- Deepened `odoo-solution-design` with mandatory
  Standard → Configured → Third-party → Low-code → Custom → External
  evaluation, OCA lookup gates, multi-company/accounting fields, a full vendor
  bill email fixture, 8 positive/8 negative triggers, and stricter outcome
  criteria.
- Registered official Odoo vendor-bill documentation and the OCA organization
  as discovery sources; no third-party or Enterprise code was copied.
- Deepened `odoo-addon-development` and `odoo-testing` references from verified
  Odoo 18 Community ORM, view, security, and test source paths; retained only
  verified material Odoo 17/19 deltas.
- Expanded both development/testing trigger datasets to 8 positive and 8
  negative cases, including adjacent-skill and generic-development near misses.
- Registered the official Odoo 18 Community source reference; source paths are
  cited in prose without redistributing Odoo source.
- Deepened `odoo-code-review` and `odoo-security-audit` references and report
  assets for evidence quality, ACL and record-rule composition, company
  isolation, scoped elevation, controller auth/CSRF, parameterized SQL,
  HTML/XSS, and batched ORM review.
- Added a safe, non-installable static defect corpus covering broad ACLs,
  company leakage, `sudo()`, controller authorization/CSRF, unsafe SQL,
  unsafe HTML, and N+1 behavior; expanded both review outcome cases and
  prohibited actions.
- Expanded both review/security trigger datasets to 8 positive and 8 negative
  prompts, including generic Python, Flask, Django, and FastAPI near misses.
- Grounded Odoo 18 controller, company-context, SQL composition, and HTML
  sanitization notes in the read-only Community source workspace; no source
  code was copied.
- Deepened `odoo-oca-development` with target-branch evidence rules, observed
  19.0 conventions, an explicit incomplete-local-OCA-18 gap, OpenUpgrade
  boundaries, 8 positive/8 negative triggers, and an outcome case.
- Deepened `odoo-version-upgrade` with separated code/schema/data/XML-ID/config
  planning, reconciliation evidence and tolerances, 8 positive/8 negative
  triggers, and a clean-room 17→18 source/target addon fixture covering a field
  rename and XML-ID change.
- Registered OCA maintainer-tools and branch-specific server-tools 19.0 and
  account-financial-tools 18.0 evidence. No live database mutation or
  third-party/Enterprise source redistribution was performed.
- Enforced source registry governance, 8/8 trigger minimums, and outcome safety
  contracts in repository validation; added a repeatable manual Claude/Codex
  evaluation protocol.
- Hardened package checks so the tap manifest and all four bundles must resolve
  exactly to the eight packaged skills.
- Added experimental 0.5.0 release notes and clean-profile Hermes smoke-test
  gates.

## [0.1.0] - Planned

- Initial experimental release with `odoo-context-discovery` and repository validation.
