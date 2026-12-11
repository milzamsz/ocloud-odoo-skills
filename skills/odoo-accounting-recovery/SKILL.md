---
name: odoo-accounting-recovery
description: Use this skill when preparing a read-only, evidence-based reconstruction plan and correction workbench for incomplete or migrated Odoo books spanning multiple accounting areas, such as bank suspense, opening balances, AR/AP, payroll, tax exceptions and historical monthly close. Compose bank statement tie-out and functional accounting; do not use for a bank-only tie-out, ordinary accounting configuration, jurisdiction-specific advice, or execution of ledger changes.
license: MIT
compatibility: Hermes Agent and Agent Skills compatible clients. Version-neutral advisory procedure; verify target version, edition and installed behavior. No Odoo runtime or model evaluation claim.
metadata:
  version: "0.1.0"
  author: OCloud
  status: experimental
  risk: read-only
  odoo:
    versions: []
    editions: []
  hermes:
    tags: [odoo, accounting, recovery, reconciliation, closing]
---

# Odoo Accounting Recovery

## Purpose
Produce a traceable baseline, cross-account recovery workbench, proposed corrections and period-close blockers for a troubled Odoo ledger. The outcome is a reviewable plan, not a changed database or statutory opinion.

## Use when
Prior-year opening, multiple clearing accounts, incomplete documents, payroll settlement, or migration defects make normal close unreliable; finance staffing or evidence is incomplete; user wants reconstruction from statements and documents rather than a fresh ERP. For single-journal statement proof use odoo-bank-statement-tieout; for routine configuration use odoo-functional-accounting.

## Required inputs
- Target identity, company, version, edition, installed addons, currency, periods, lock status and accounting framework (unknown explicitly marked).
- Approved immutable exports or isolated restored copy, official bank/wallet sources, original business documents, prior signed TB, existing accounting policies; source coverage and missing evidence.
- Owner, accountant, tax agent (if needed), finance fact-confirmers and execution boundary. No qualified approver means provisional work only.

## Workflow
1. Load odoo-context-discovery when identity or version is unknown. Preserve existing project decisions; identify snapshot date, DB/company, independent external evidence, source hashes and source register. Never assume a connector label means production. Use odoo-deployment-operations for separate approved isolated restore.
2. Build baseline by code (Decimal): posted TB rollforward, bank external tie, clearing open/reconciled lines, historical AR/AP, drafts separately, payroll liabilities, revenue/cost cut-off, BS schedules, and statutory status. Cite source row/record/month for every finding; unknown amounts remain unknown. Do not add overlapping populations.
3. Delegate bank work to odoo-bank-statement-tieout; its three control groups and deterministic results are authoritative for that scope. Reuse its source IDs and matches, do not build a second bank matcher.
4. Triage across domains using the same allocation registry. Reconcile valid existing records before proposing recognition; use source ID then reference/party/amount/date, verify company, currency, signs, already applied allocations, partial/bulk/refund/reversal. Grade evidence A existing valid document + payment, B sufficient source for missing document, C identifiable purpose with incomplete detail (provisional approval only), D uncertain/conflicting hold. Confidence is not approval.
5. Use odoo-functional-accounting for journal design. Separate invoice/bill/payment/receipt from recognition. Reconstruct historical residual at cutoff using valid dated reconciliation effects; a current residual filtered by invoice date is not historical aging. Trace opening and migration counterparts, never plug equity or bank. Verify project and cost period, asset vs expense, advance vs revenue.
6. Payroll: historical register is pattern only; identify service month, employer and actual gross/net/deductions. Trace salary-labelled funding as potential own/intercompany transfer before expense. Settle existing liability rather than post expense again; employee deductions not additional employer cost. Confirm statutory remittance components; net-only confirmed pay may be provisional with accountant approval, never a complete gross payroll. Do not build payroll engine.
7. Give Finance only targeted factual questions (who, what, which period/project/entity/account received funds). Ask accountant for policy, classification, cut-off and exact adjustment approval; tax agent for legal rules and effective dates. Hand Indonesian rules to odoo-indonesia-accounting; other jurisdictions require current official sources and appropriate expert. Do not infer registration from turnover alone.
8. Produce balanced draft proposals with evidence, amount/formula, date, company, account roles, debit/credit, original move IDs, reconciliation/settlement vs reversal, dependencies and exact approver. Check duplicate recognition and all source totals. No unsupported invoice, tax or missing-bank-leg fabrication. Code-based checks must be saved.
9. Plan isolated rehearsal and production approval separately. Stop at proposal; no posting, reconciliation, create, delete, reset, SQL write, tax change or lock changes in any database. Release actions belong to approved execution procedures and named runtime capabilities, not this skill. Final close blocked by material evidence gaps or absent approval. Label provisional management reporting.

## Required output
Use [recovery report](assets/recovery-report.md) and [workbench contract](references/workbench-contract.md). Deliver evidence register, baseline controls, findings with confidence/impact, workstream allocations, correction proposals, targeted questions, sequential close gates, known limitations, approvals and next owner. Use [decision rules](references/decision-rules.md) for ambiguous cases. Client data and reports stay out of Git and public logs. Keep output in authorised restricted storage.

## Verification and escalation
- Every number computed and traceable, every draft balanced; source coverage and populations bridged.
- No source allocation duplicated; historical aging and bank balances independently checked.
- Facts, assumptions, candidate classifications, approval and execution distinct.
- Stop on wrong DB, unknown legal owner, missing bank statements, unresolved tax, conflicting evidence, lock or drift; continue independent read-only work.
- No new capability/version support claim; require human accounting review and runtime evaluation before promotion.
