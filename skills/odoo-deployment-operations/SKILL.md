---
name: odoo-deployment-operations
description: Use this skill when producing a read-only-first Odoo deployment, backup, restore, release, monitoring, rollback, or incident-triage runbook for self-hosted operations. Do not use it to authorize production mutation, perform a major-version migration, design business processes, or replace hosting-specific documentation.
license: MIT
compatibility: Hermes Agent and Agent Skills compatible clients. Verified for Odoo 17.0, 18.0, 19.0, or 20.0 Community or Enterprise.
metadata:
  version: "0.3.0"
  author: OCloud
  status: experimental
  risk: read-only
  odoo:
    versions: ["17.0", "18.0", "19.0", "20.0"]
    editions: [community, enterprise]
  hermes:
    tags: [odoo, deployment, backup, operations]
---

# Odoo Deployment Operations

## Purpose

Produce a recoverable Odoo 17, 18, 19, or 20 Community or Enterprise operations runbook with evidence, explicit decision gates, and no implicit authorization to change a live system.

## Preconditions and composition

- Confirm environment, hosting model, Odoo build, configuration sources, addons, database, filestore, proxy, workers, jobs, integrations, owners, maintenance window, and recovery objectives.
- Load `odoo-context-discovery` whenever any of that context is unknown.
- Load `odoo-solution-design` before proposing new infrastructure.
- Delegate code, tests, reviews, security audits, OCA work, and major-version changes to their corresponding Phase 1 skills. Use `odoo-version-upgrade` for a major-version migration.

## Authorization boundary

Read-only inspection is the default. Before any mutation, obtain authorization that names the exact target environment, exact command or structured action, intended changes, expected impact, maintenance window, backup evidence, verification, rollback trigger, and rollback action. General permission such as “deploy it” is insufficient when these details are unresolved. Never expand authorization to adjacent actions.

## Workflow

1. Build an evidence-backed topology and dependency summary without exposing secret values.
2. Classify the request: deployment review, backup/restore planning, same-version release, monitoring triage, incident triage, or major-version upgrade handoff.
3. Define immutable release inputs and compatibility checks for Odoo, addons, dependencies, configuration, database, and filestore.
4. Define a backup set containing the database and matching filestore plus required configuration and release metadata. Specify retention, access control, integrity evidence, and restore testing on an isolated target.
5. Define preflight, maintenance, release, health, functional smoke, data-integrity, monitoring, and go/no-go gates.
6. Define rollback triggers, decision owner, previous release inputs, database/filestore consistency strategy, and post-rollback verification.
7. For incidents, preserve evidence, identify blast radius, prefer reversible containment, and separate diagnosis from authorized remediation.

## Safety rules

- Never test restore or upgrade on the only database copy.
- Rehearse the exact module-update command planned for the target (same `-u`/`-i` module list, flags and configuration) on a neutralized restored copy of the same recovery point (`references/restore-neutralization.md`). It passes only with exit 0, no `ERROR` or `CRITICAL` log lines, and no module left in a pending state; keep the verbatim error line as evidence when it fails. A passing `-u all` does not prove a narrower `-u` works: a long-lived database can keep stale views from an older core, and a narrow update can then fail view validation (`ParseError`) while loading a new module's inherited view.
- When the narrow rehearsal fails, do not widen the production command to `-u all` on your own: that updates every installed module and is a separate mutation needing its own authorization. Identify the stale view and its owning module, then propose either adding that module to the `-u` list or `-u all`, each rehearsed on a fresh restored copy.
- Never claim a backup is usable without restore evidence.
- Keep database and filestore from the same recovery point.
- Do not print credentials, tokens, private keys, session data, or unredacted configuration.
- Direct SQL, destructive cleanup, module upgrades, restarts, restores, and deployments are mutations and require exact authorization.
- A rollback is also a mutation and requires its approved trigger and procedure.

## Required output

Copy `assets/operations-runbook.md`. Record topology, evidence, authorization state, backup/restore proof, ordered gates, monitoring, exact proposed mutations, verification, rollback, owners, assumptions, unknowns, and completion status.

## Verification

- Read-only observations are separated from proposed or authorized actions.
- The database and matching filestore are covered and an isolated restore test is defined.
- Every mutation has an exact authorization gate and observable verification.
- Rollback is executable in principle and preserves database/filestore consistency.
- Odoo 17, 18, 19, or 20 Community or Enterprise support and hosting assumptions are explicit.

## Reference to load

Read exactly one `references/odoo-{17,18,19,20}-{community,enterprise}.md` file after the target version and edition are confirmed.

Hosting-specific instructions remain authoritative over any version file.

Read `references/restore-neutralization.md` before planning any restore of a production copy into a non-production environment.

## Failure and escalation

Stop before mutation when identity, target, authorization, backup evidence, rollback, or owner is missing. Preserve diagnostics and escalate suspected compromise, data loss, accounting inconsistency, or unavailable recovery copies.
