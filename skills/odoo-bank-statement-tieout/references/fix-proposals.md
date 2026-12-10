# Correction proposals

Load at workflow step 7, or when the user asks for corrections. This skill writes proposals; it does not execute them.

## What a proposal contains

| Field | Content |
|---|---|
| Finding | the gap it closes (journal, period, direction, lines by id, amount) |
| Proposed correction | one of the patterns below, in plain words |
| Journal impact | every entry created, reset, cancelled or changed, with debit/credit per account; side effects (see below) |
| Preconditions | lock dates, open period, evidence in hand, reconciliations that will be undone |
| Approvals | Finance confirms the facts, the accountant approves the accounting, the owner authorizes production |
| Verification | the map re-run and the checks that must change, and those that must not |

## Side effects to state in every proposal

Undoing a reconciliation is not neutral in Odoo: it can remove exchange-difference entries, reverse cash-basis tax entries, and leave payments without a counterpart. Creating or editing a statement line can post its entry automatically. List these per proposal after checking them on the target version's source; if unsure, say so, and the separate procedure's simulation must show them.

## Before proposing a new entry

For a bank row Odoo lacks, search every posted journal item on the bank account (any journal, nearby dates) before proposing to add it: same amount, and also combined or split entries whose label, reference or counter-lines could include it (one credit of 100.00 booking fees of 80.00 and 20.00). A miscellaneous entry may already book it. If one exists or is a candidate, report it and hold the proposal until Finance confirms; adding it again would book the amount twice.

## Patterns

**A. Documents for suspense lines.** Only when the origin is confirmed as a new sale or purchase: a customer invoice (money in) or vendor bill (money out) for the bank amount, dated on the bank date, on the account the accountant confirms. Unknown counterparties share one placeholder partner, and the document is not posted while the placeholder remains. Key each proposal by company and statement line id (for example `ref = STL-<statement line id>`) so a later run cannot propose or create a second one. Tax only when the company is tax-registered and the accountant confirmed it. Transfers, refunds, loans and payments of existing invoices are not documents: propose a transfer pair, a refund match, a loan account or a reconciliation instead.

**B. Lines the bank file does not contain.** Only for lines the user named after review. Typical case: receipts typed by hand as bank lines with a monthly manual offset entry that keeps the balance tied. Before proposing it, trace and show: that the line's reconciliation links to documents not paid by any other bank row, that the offset entry is the exact counterpart (same clearing account, amount and period, its label or reference pointing to these lines), and the movement on each account per entry. When either cannot be shown, report the finding without a cancellation proposal. Proposal: undo the line's reconciliation, cancel its entry (keep it for audit), and reduce or cancel the matching offset entry. Expected result: month-end bank balances unchanged, the clearing account moves by exactly the removed total, the affected invoices open again.

**C. Clean re-import of a period.** When a journal holds far more lines than the bank export (hundreds, across months): normalized files with passing roll-forward checks, the list of reconciliations to restore, removal and re-import on a restore, re-match, map re-run. Its own plan and approval.

## Handover to a separate procedure

This skill stops at the proposal. The separate procedure (not this skill) does the rest:

1. **Simulate** a proposal only on a disposable restore that is isolated and neutralized (outgoing mail, crons and integrations off). Record the before/after of the checks and every side effect.
2. **Production preview** is read-only: queries that list exactly the records the correction will touch. Never write and roll back on production.
3. **Execution** is a separate procedure written with `odoo-deployment-operations`, not run from this skill. It binds the owner's authorization to the target database and the exact list of records, requires a backup that has been restored successfully, checks lock dates and the audit trail, names who runs it and who verifies, and defines the rollback trigger and its verification. Scripts used there are dry-run by default, idempotent, and abort on a failed self-check.
