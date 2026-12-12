# Odoo operations runbook

## Scope and topology
- Odoo version / edition:
- Target environment / hosting:
- Release, addons, database, and filestore:
- Proxy, workers, jobs, and integrations:
- Owners / recovery objectives:
- Evidence:
- Assumptions / unknowns:

## Authorization
- Read-only observations:
- Proposed mutations:
- Authorization status and approver:
- Exact target, action, impact, and window:

## Backup and restore evidence
- Database and matching filestore recovery point:
- Configuration / release metadata:
- Integrity check:
- Isolated restore test and evidence:
- Upgrade rehearsal: exact command (module list, flags, config), restored copy and recovery point, exit status, log evidence (no ERROR/CRITICAL, no module pending):
- Retention / access:

## Run sequence and gates
- Preflight:
- Go / no-go:
- Authorized release or recovery steps:
- Health and functional smoke:
- Data-integrity checks:

## Monitoring and incident evidence
- Metrics / logs / alerts:
- Blast radius:
- Reversible containment:

## Rollback
- Trigger and decision owner:
- Previous release and consistent data state:
- Exact rollback action:
- Post-rollback verification:

## Completion status / unresolved blockers
-
