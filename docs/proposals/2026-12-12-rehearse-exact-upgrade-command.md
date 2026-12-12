# Learning proposal: rehearse the exact upgrade command, not `-u all`

Destination: ocloud-odoo-skills `skills/odoo-deployment-operations/SKILL.md`   Branch: `learn/rehearse-exact-upgrade-command` (version 0.3.0: additive workflow step)   Author harness: Claude Code
Type: edit existing skill

## Observed problem
A vendored-addon refresh was verified by the builder with `-u all` on a restored production copy (clean). The release note then told operators to run only `-u <two changed modules>`. Re-running that narrower command on another restored copy of the same production snapshot failed: the new module's inherited settings view failed validation (`ParseError`, `<action> is not a valid action on res.config.settings`) because the database carried a stale settings view from an older core. `-u all` on the same copy passed.

## Reusable rule
Rehearse the exact module-update command planned for the target (same `-u` module list) on a restored copy of that target. A passing `-u all` does not prove a narrower `-u` works.

## Review (OMP, merakit-ai/cx/gpt-6-luna, 2026-12-12)
CHANGES requested and applied: minor version bump, proposal moved to `docs/proposals/`, outcome eval case added, runbook field added, pass criteria and a failure path that does not widen to `-u all`, paraphrased error string removed.

## Applies when / does not apply when
Applies to same-version releases that update or add modules on a long-lived database (restored from production, carried across core updates). Does not apply to fresh test databases, or when the release command is `-u all` anyway.

## Evidence
Odoo 20 CE, 2026-12-12: `-u <2 modules>` on a neutralised production copy → registry load failed with the ParseError above; `-u all` on the same copy → exit 0, no ERROR/CRITICAL lines, 0 modules in a pending state. The release note was corrected before any production upgrade. No client data in this proposal.

## Duplicates checked
`odoo-deployment-operations` (safety rules, workflow), `odoo-version-upgrade` (`references/odoo-20.md`, `openupgrade-workflow.md`: stale views are checked only after major-version hops), `odoo-testing`. None says the rehearsed command must equal the release command.

## Review request
Codex: correctness of the explanation (stale view vs narrow update), wording fits the skill's safety rules, no client identifiers, `make validate` / `make test`.
