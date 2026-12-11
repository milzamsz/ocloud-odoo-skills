# OCloud Odoo Skills

A curated, version-aware collection of Odoo skills for Hermes Agent and other clients compatible with the Agent Skills specification.

The repository teaches agents how to analyze, design, implement, review, test, secure, migrate, and operate Odoo solutions. It does **not** replace Odoo source code, project specifications, official documentation, OCA repositories, or controlled integration tools.

## Project status

- Stage: Phase 1 stable; Phase 2 domain and technical skills experimental; Phase 3 controlled
  live integration in progress
- Stable targets: Odoo 18.0 Community; Odoo 20.0 Community and Enterprise
  (human-reviewed evidence set, 2026-10-25, see `docs/EVALUATION-SUMMARY-ODOO-20.md`)
- Verified-experimental targets: Odoo 17.0 Community/Enterprise, 18.0 Enterprise,
  and 19.0 Community/Enterprise (source-level evidence; for Odoo 20, two fixture addons installed and
  tested on disposable CE and EE databases with one executed flow per skill
  domain, and a 46-case skill outcome evaluation with 46 passes recorded in
  `docs/EVALUATION-SUMMARY-ODOO-20.md`, human review passed; per-skill claims
  remain gated by complete evidence). OCA 20.0 branches exist upstream but are mostly unported; all six installable OCA 20 modules with tests pass on both Odoo 20 editions;
  `odoo-live-mutation` support is decided by the shared capability contract; its
  five capabilities pass the disposable Odoo 20 CE and EE mutation matrix, and the
  Odoo 20 development and staging cells are approved in the merged shared contract
  (production stays denied).
- Runtime priority: Hermes Agent
- Format: Agent Skills (`SKILL.md`)
- Distribution: Hermes custom skill tap and external skill directory

## Why this repository exists

Public Odoo skill repositories contain valuable patterns, but they frequently mix:

- multiple Odoo versions without explicit boundaries;
- generic development advice with Odoo-specific constraints;
- knowledge, executable tools, and automation in one package;
- Community, Enterprise, OCA, and custom conventions;
- safe read operations with state-changing production operations.

OCloud Odoo Skills creates a controlled layer that is:

1. **Outcome-based**: each skill solves a coherent task.
2. **Version-aware**: version and edition are detected before recommendations are applied.
3. **Standard-first**: evaluate Odoo Standard, configuration, and OCA before custom code.
4. **Evidence-grounded**: repository instructions and target source code outrank generalized guidance.
5. **Safe by default**: live systems are read-only unless an authorized workflow explicitly permits mutation.
6. **Evaluated**: trigger behavior and task outcomes are tested before release.
7. **Portable**: Hermes is the primary runtime, but the skill content follows the open specification.

## Phase 1 skills

| Skill | Purpose |
|---|---|
| `odoo-context-discovery` | Detect version, edition, repository layout, dependencies, runtime, and risk context. |
| `odoo-solution-design` | Decide whether a requirement needs standard features, configuration, OCA, low-code, custom addon, or external service. |
| `odoo-addon-development` | Implement controlled Odoo addon changes with security, tests, documentation, and upgradeability. |
| `odoo-code-review` | Review correctness, maintainability, performance, upgradeability, and production readiness. |
| `odoo-security-audit` | Audit ACLs, record rules, public methods, controllers, `sudo()`, SQL, HTML, and data isolation. |
| `odoo-testing` | Select and implement the appropriate Python, JavaScript, tour, access, migration, and performance tests. |
| `odoo-oca-development` | Apply OCA-oriented module structure, tooling, documentation, and contribution conventions. |
| `odoo-version-upgrade` | Plan and verify module and database migration between major Odoo versions. |

## Phase 2 domain and technical skills

| Skill | Purpose |
|---|---|
| `odoo-functional-sales` | Design CRM and sales order-to-cash processes through invoice readiness. |
| `odoo-functional-purchase` | Design procure-to-pay processes through vendor bill matching readiness. |
| `odoo-functional-inventory` | Design warehouses, routes, stock documents, and valuation impact flags. |
| `odoo-functional-accounting` | Design accounting controls, posting, reconciliation, and closing. |
| `odoo-bank-statement-tieout` | Map every bank statement line to its Odoo transaction, tie out Odoo against the bank's files, and write correction proposals for approval (read-only). |
| `odoo-accounting-recovery` | Prepare read-only cross-account reconstruction proposals and closing blockers; compose bank tie-out and functional accounting. Experimental, runtime evaluation pending. |
| `odoo-indonesia-accounting` | Assess Indonesian localization with assumption-bound tax and PSAK analysis. |
| `odoo-integration-design` | Design external-system boundaries, idempotency, and recovery contracts. |
| `odoo-reporting` | Choose and design Odoo report mechanisms with access and performance controls. |
| `odoo-functional-pos` | Design POS sessions, payments, offline recovery, and stock handoff. |
| `odoo-functional-manufacturing` | Design BoM-to-production processes, exceptions, and inventory handoff. |
| `odoo-deployment-operations` | Produce read-only-first deployment, backup, rollback, and monitoring runbooks. |
| `odoo-data-model-diagram` | Produce bounded logical Odoo ORM DBML diagrams from source and read-only metadata. |
| `odoo-dynamic-dashboard` | Generate validated, installable dashboard XML for the NexGen `dynamic_dashboard_ai_nexgen` addon on Odoo 20 Community. |
| `odoo-process-flowchart` | Map an agreed Odoo process as an interactive swimlane page with exception cases and one PNG per chapter. |
| `odoo-code-tracing` | Trace a bounded Odoo execution path and report source-evidenced side effects and security boundaries (18/19 Community, 20 Community/Enterprise; experimental). |
| `odoo-website-portal` | Design website pages, portal documents, and public routes with verified access, template, and asset boundaries (17 to 20; experimental). |

Third-party skill inventory and scope decisions: [third-party coverage review](docs/THIRD-PARTY-COVERAGE.md) and the earlier [mart337i/odoo-skills review](docs/MART337I-COVERAGE.md).

These skills are experimental. They use a stable Odoo 18 Community baseline
and verified-experimental source/module evidence for the other five 17/18/19
Community/Enterprise cells. Target installation and behavior still require
case-specific evidence. They compose the Phase 1 workflows rather than
duplicating discovery, solution design, implementation, testing, assurance, or migration. See
[Phase 2 skill boundaries](docs/PHASE-2-SKILL-BOUNDARIES.md).

## Phase 3 controlled live integration

Phase 3 adds read-only live context and query procedures, followed by
capability-specific approval-gated mutation. Skills remain procedural:
`hermes-plugin-odoo` owns Hermes context, guards, and metadata-only audit;
`odoo-rust-mcp-agent` owns typed execution and policy.

Production remains read-only. Generic write tools are not agent-facing
capabilities. See [Phase 3 skill boundaries](docs/PHASE-3-SKILL-BOUNDARIES.md)
and [interface contract](docs/PHASE-3-INTERFACE-CONTRACT.md).

| Skill | Purpose |
|---|---|
| `odoo-live-context` | Verify configured instance, company, model metadata, and effective read access. |
| `odoo-live-read` | Execute bounded least-data record reads with domain interpretation handoffs. |
| `odoo-live-mutation` | Prepare capability-specific approval packets; runtime remains blocked when capability gates are incomplete. |

## Repository structure

```text
.
├── README.md
├── PRODUCT-SCOPE.md
├── DOMAIN-MODEL.md
├── ARCHITECTURE.md
├── TECHNICAL.md
├── DESIGN.md
├── PLAN.md
├── AGENTS.md
├── CHANGELOG.md
├── MANIFEST.md
├── CONTRIBUTING.md
├── SECURITY.md
├── Makefile
├── pyproject.toml
├── skills.sh.json
├── bundles/
├── docs/
├── evals/
├── prompts/
├── schemas/
├── scripts/
├── skills/
├── sources/
├── templates/
└── tests/
```

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
make validate
make test
```

## Use as a Hermes external skill directory

Clone the repository and add the skills directory to the Hermes profile configuration:

```yaml
skills:
  external_dirs:
    - /absolute/path/to/ocloud-odoo-skills/skills
```

Then reload or restart Hermes. Files under an external directory may still be modified by Hermes when the process has write permission. Use filesystem permissions and review gates when the repository must be immutable.

## Use with Claude Code

The repository is a Claude Code plugin: `.claude-plugin/plugin.json` points at `skills/`, and `.claude-plugin/marketplace.json` lets you add the checkout as a local marketplace. For a project-level install, symlink or copy the skills you need into the project's `.claude/skills/` or `.agents/skills/` directory; each skill is self-contained.

## Use as a Hermes skill tap

After publishing the repository:

```bash
hermes skills tap add milzamsz/ocloud-odoo-skills
hermes skills search odoo
hermes skills install milzamsz/ocloud-odoo-skills/odoo-context-discovery
```

Bundles are installed separately under `~/.hermes/skill-bundles/` because a bundle groups already installed skills; it does not install them.

## Documentation map

- [AI wiki](docs/wiki/index.md): the fastest way for an agent (or a person) to learn this repository; also indexed by `llms.txt`
- [Product scope](PRODUCT-SCOPE.md)
- [Domain model](DOMAIN-MODEL.md)
- [Architecture](ARCHITECTURE.md)
- [Technical specification](TECHNICAL.md)
- [Skill design system](DESIGN.md)
- [Implementation plan](PLAN.md)
- [Agent instructions](AGENTS.md)
- [Contribution guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Skill authoring standard](docs/SKILL-AUTHORING-STANDARD.md)
- [Testing and evaluation](docs/TESTING-AND-EVALUATION.md)
- [Hermes integration](docs/HERMES-INTEGRATION.md)
- [Source hierarchy](docs/ODOO-SOURCE-HIERARCHY.md)

## Non-goals

This repository does not:

- provide an unrestricted production Odoo operator;
- embed customer credentials or database secrets;
- replace `odoo-rust-mcp-agent` or `hermes-plugin-odoo`;
- guarantee compatibility based only on a version label;
- copy third-party skills without license and provenance review;
- treat generated code as complete before executable verification.

## Related OCloud repositories

```text
ocloud-odoo-skills      procedural knowledge, workflows, references, evaluation
hermes-plugin-odoo      Hermes tools, hooks, commands, and policy integration
odoo-rust-mcp-agent     controlled Odoo discovery and operation interface
```

## License

Original OCloud content is released under the MIT License. Third-party source material must remain governed by its own license and the clean-room rules in `sources/SOURCE-POLICY.md`.
