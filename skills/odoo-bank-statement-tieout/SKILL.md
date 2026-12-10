---
name: odoo-bank-statement-tieout
description: Use this skill when tying out Odoo bank or wallet journals against the bank's own statement files for a period - mapping every bank statement line to the invoice, bill, payment, transfer or entry behind it, finding lines Odoo has that the bank file does not (hand-typed or double-imported), explaining suspense, outstanding-receipt or internal-transfer balances, and preparing dry-run-first draft or removal fixes before a period lock. Do not use it to configure bank journals or synchronization, design a chart of accounts, build an import addon, reconcile a single document in the UI, or import one file through a live MCP capability.
license: MIT
compatibility: Hermes Agent and Agent Skills compatible clients. Procedure is version-independent; the SQL notes in references/schema-notes.md were verified on Odoo 20.0 Community only. Requires a restorable copy of the target database and the bank's statement files.
metadata:
  version: "0.1.0"
  author: OCloud
  status: experimental
  risk: controlled-write
  odoo:
    versions: []
    editions: []
  hermes:
    tags: [odoo, accounting, bank, reconciliation, tie-out, period-close, suspense]
---

# Odoo Bank Statement Tie-out

## Purpose

Produce, for one company, a set of bank / wallet journals and a period:

1. a reviewable map of every statement line to the Odoo transaction behind it;
2. a two-layer tie-out: the map equals Odoo, and Odoo equals the bank's files;
3. only on explicit approval, dry-run-first fix scripts, rehearsed on a restored copy before production.

The map explains the ledger; it never changes it. Gaps between Odoo and the bank are findings to report, not numbers to force to zero.

## Use when

- a period close needs proof that every bank journal ties to the bank, line by line and month by month;
- a suspense, outstanding-receipt or internal-transfer account holds lines nobody can explain;
- Odoo shows more lines than the bank export (double imports, hand-typed receipts, old migration lines);
- Finance needs a workbook to decide, line by line, what each unmatched line is;
- drafts (invoices, bills) must be prepared for unclassified lines, or wrong lines removed, before the lock.

## Do not use when

- setting up bank journals, payment methods or bank synchronization, or designing accounts: `odoo-functional-accounting`;
- Indonesian tax treatment of the drafts: `odoo-indonesia-accounting`;
- building or fixing a statement import module: `odoo-addon-development`;
- importing one file into development or staging through a named MCP capability: `odoo-live-mutation`;
- a one-off reconciliation of a single invoice in the UI.

## Required inputs

- Odoo version and edition (`odoo-context-discovery`). Schema details differ by version: read `references/schema-notes.md`.
- Identity of the target database: company, journal codes, highest move id. Compare them with what the user calls production before trusting any read (a connector named "prod" can point at another database).
- Per journal: the bank's statement files for the whole period plus one month after, with opening and closing balances.
- The company's clearing accounts by role: suspense, outstanding receipts, outstanding payments, internal transfer, cash-without-statement. The user names the codes; never guess them.
- Tax registration status (drafts carry no tax when the company is not registered).
- Who confirms (Finance), who approves (accountant), who gives the production go (owner).

## Workflow

1. **Discover and confirm identity.** Version, edition, company, journals, clearing accounts. Write unknowns down as questions.
2. **Get a faithful copy.** Ask before touching production in any way, a dump included. Restore the dump as a new local database so record ids equal production. If the local Odoo core is older than the production schema, add the missing columns on the copy only or read with plain SQL; never run a module upgrade on the only copy.
3. **Normalize bank evidence.** One table per journal: date, label, reference, signed amount, running balance, source file and row. Anchor every month-end on the bank's closing balance. Method: `references/tie-out-method.md`.
4. **Classify every statement line** by its counter-line account and reconciliation: Matched, Matched (partial), Transfer, Transfer open, Receipt unmatched, Suspense, Cancelled, Review. Rules: `references/classification-rules.md`.
5. **Run both check layers and report them separately.**
   - Map = Odoo: line counts and monthly sums per journal equal the ledger. Any difference is a bug in the map; fix the map.
   - Odoo = bank files: each line found on the statement file or not; month-end balance against the bank. Differences are findings.
6. **Build the workbook.** Sheet per journal, a summary with both check layers, how-to sheets (English plus the team's language), a decision column, production and local links. Layout: `references/workbook-layout.md`; how-to text: `assets/howto-en.md`, `assets/howto-id.md`. Client data stays outside Git.
7. **Propose fixes, then stop for approval.** Drafts for suspense lines, removal of lines not on the bank file, or a clean re-import of the period. Contract and patterns: `references/fix-scripts.md`. Order: local rehearsal, production dry run, owner's explicit go, fresh backup, apply, re-run the map on a new dump.
8. **Stop on external blockers.** When the remaining gaps need data only the client has (missing statement rows, a full wallet export), report the gap table and the exact data needed, once, and stop. Do not re-run, re-word or edit data to close the gap.

## Decision rules

- The bank's closing balance outranks any spreadsheet running balance.
- A line Odoo has and the bank file lacks is not deleted because a check fails; it is listed with its evidence and the user decides.
- Cancelled lines are excluded from evidence matching, or a cancelled duplicate consumes the real line's match.
- Many unexplained extra lines in one journal (hundreds, across months) point to a clean re-import, not line-by-line edits.
- One draft per statement line, keyed by `STL-<statement line id>` in `ref`; a re-run never creates a second one.
- Partners that cannot be identified get one shared placeholder partner, never one partner per code.

## Safety rules

- Production is read-only unless the user gives an explicit yes for that exact action; a dump counts as touching production.
- Never post an entry, never unlink a posted entry, never edit a posted line to make a check pass. Removal means unreconcile, reset to draft, cancel.
- Every fix script is a dry run unless `APPLY=1`, rolls back when its self-check fails, and is rehearsed on a restored copy first.
- Take and name a backup before any production apply, and state the rollback path.
- Bank files, workbooks and dumps never go into Git. Commit scripts only when the user asks.

## Required output

- The workbook (path outside Git) and a short report: per journal, line counts by status, both check layers with their results, and the gap table (journal, period, amount, lines, data needed).
- For each proposed fix: what it changes, its dry-run output, its self-check, and the approval it waits for.
- Open questions for Finance and the accountant, numbered.

Shape of the report: `assets/example-report.md` (synthetic).

## Verification

- Map = Odoo: zero differences in line counts and monthly sums for every journal.
- Odoo = bank files: every difference listed with its lines; none hidden or forced.
- After any applied fix: the map re-run on a fresh dump shows the expected change and nothing else (month-end bank balances unchanged where the fix should not move them).

## References to load

- `references/tie-out-method.md`: always, before step 3.
- `references/classification-rules.md`: always, before step 4.
- `references/schema-notes.md`: before writing any SQL or ORM read.
- `references/workbook-layout.md`: before step 6.
- `references/fix-scripts.md`: only when the user asks for fixes (step 7).

## Failure and escalation

- Connector or database identity does not match production: stop and ask which database is meant.
- Map = Odoo shows a difference: the map is wrong; fix it before reporting anything else.
- A fix's self-check fails: it has rolled back; report the difference and do not retry with a looser check.
- Evidence is missing or the user cannot supply it: deliver the map with the gaps marked and stop.
