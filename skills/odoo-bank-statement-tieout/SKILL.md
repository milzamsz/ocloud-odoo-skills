---
name: odoo-bank-statement-tieout
description: Use this skill when tying out Odoo bank or wallet journals against the bank's own statement files for a period - mapping every bank statement line to the invoice, bill, payment, transfer or entry behind it, finding lines Odoo has that the bank file does not (hand-typed or double-imported) and bank rows Odoo lacks, explaining suspense, outstanding-receipt or internal-transfer balances, and writing correction proposals for accountant and owner approval before a period lock. Do not use it to configure bank journals or synchronization, design a chart of accounts, build an import addon, reconcile a single document in the UI, or execute corrections in a live database.
license: MIT
compatibility: Hermes Agent and Agent Skills compatible clients. The procedure is version-independent; references/schema-notes.md was checked against Odoo 20.0 Community and lists what differs on 17 to 19. Needs a restorable copy of the target database or approved exports, plus the bank's statement files. Runtime use is untested on Codex, OMP and Hermes (static format only).
metadata:
  version: "0.1.3"
  author: OCloud
  status: experimental
  risk: read-only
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
2. a two-way tie-out: Odoo lines missing from the bank file, and bank rows missing from Odoo;
3. correction proposals (what, why, journal impact, approvals needed), not their execution.

The skill reads and explains; it never changes the ledger. Gaps between Odoo and the bank are findings, not numbers to force to zero.

## Use when

- a period close needs proof that every bank journal ties to the bank, line by line and month by month;
- a suspense, outstanding-receipt or internal-transfer account holds lines nobody can explain;
- Odoo shows more lines than the bank export (double imports, hand-typed receipts, old migration lines), or fewer;
- Finance needs a workbook to decide, line by line, what each unmatched line is.

## Do not use when

- setting up bank journals, payment methods or bank synchronization, or designing accounts: `odoo-functional-accounting`;
- Indonesian tax treatment of proposed documents: `odoo-indonesia-accounting`;
- building or fixing a statement import module: `odoo-addon-development`;
- importing one file into development or staging through a named MCP capability: `odoo-live-mutation`;
- executing an approved correction: write a separate procedure with `odoo-deployment-operations` (see `references/fix-proposals.md`);
- a one-off reconciliation of a single invoice in the UI.

## Required inputs

- Odoo version and edition (`odoo-context-discovery`).
- Approved exports, or an isolated restore prepared as in workflow step 2.
- Identity of the target database: company (and its root company), journals, highest move id. Compare them with what the user calls production before trusting any read; a connector named "prod" can point at another database.
- Per journal: the bank's statement files for one month before the period, the whole period and one month after, with opening and closing balances, and the journal currency.
- The company's clearing accounts by role: suspense, outstanding receipts, outstanding payments, internal transfer, cash-without-statement. The user names them; never guess.
- Tax registration status, lock dates, and who confirms (Finance), approves (accountant) and authorizes production (owner).

## Workflow

0. **Standard first.** Check what Odoo already shows on the target version: statement balances and their warnings, the bank reconciliation view, journal item exports filtered by journal and period. Use them when they answer the question; build a custom extraction only for what they cannot give (line-by-line comparison with the bank file, status per line), and say why.
1. **Discover and confirm identity.** Version, edition, company, journals, clearing accounts, currencies. Write unknowns down as questions.
2. **Get a faithful copy as input.** The input is either approved exports or an isolated restore of a production dump, prepared outside this skill (`odoo-deployment-operations`) after the user's explicit yes: a new database on a core and addon set that matches production, with outgoing mail, crons and integrations disabled before any Odoo process starts on it. If neither exists, ask for it and stop at evidence collection. Read the restore through `odoo shell` or SQL only, never by running the web server against it. When the schema does not match, read with plain SQL from the verified schema; do not run module upgrades to make it load.
3. **Normalize bank evidence.** One table per journal; each file must pass `opening + movements = closing` before use. Method: `references/tie-out-method.md`.
4. **Classify every statement line.** Matched, Matched (partial), Transfer, Transfer open, Receipt unmatched, Suspense, Cancelled, Review. Rules: `references/classification-rules.md`.
5. **Run the checks, reported separately.**
   - Map = Odoo: the map holds exactly the Odoo statement-line population (ids, counts, totals) per journal and month, with posted, draft and cancelled counted apart.
   - Bank account roll-forward: statement lines + bank-account entries without a statement line = ledger movement; the second group is listed.
   - Odoo = bank files: lines in Odoo not on the file, rows on the file not in Odoo, ambiguous matches, and month-end balances.
6. **Build the workbook.** Layout: `references/workbook-layout.md`; how-to text: `assets/howto-en.md`, `assets/howto-id.md`. Client data stays outside Git.
7. **Write correction proposals, then stop.** For each finding: proposed correction, full journal impact, preconditions, approvals. Contract: `references/fix-proposals.md`. Execution is a separate, approved procedure.
8. **Stop on external blockers.** When the remaining gaps need data only the client has (missing statement rows, a full wallet export), report the gap table and the exact data needed once, and stop. Do not re-run, re-word or edit data to close a gap.

## Script

`scripts/tieout_check.py` (read-only; reads CSV files only, never a database) classifies every statement line, matches Odoo lines to bank rows, and runs the three check groups and the cross-checks with code, so the numbers do not vary between runs.

- When: after step 3, once the bank file and the Odoo extracts are in this normalized CSV form (bank file with `# Statement period`, `# Opening balance`, `# Closing balance` header lines; statement lines with `state`, `counter_account`, `reconciled_with`, `residual`; every posted line on the bank account, any journal, opening included).
- Arguments: `--bank`, `--lines`, `--ledger`, `--period-start`, `--period-end`; optional `--window` (days, default 3), `--ref-pattern`, `--neighbours-complete` (only when the month before and after are complete on both sides), `--json`.
- Output: Markdown (or JSON) with status counts, totals, roll-forward, month-end difference, gap lists and the cross-checks.
- Failure: exit 1 on bad input; exit 2 when a cross-check fails, which means the evidence is inconsistent (an incomplete bank file, a missing ledger line): fix the evidence first, never the numbers.
- Effect on the workflow: its numbers are the report's numbers. The script decides counts and pairings; judgement (what a gap is, which proposal fits) stays with the reviewer. It maps the counter-account to a role by name (`suspense`, `outstanding receipts`, `transfer`, `receivable`, `payable`); rename the column values to those words when the chart of accounts uses other names.

## Decision rules

- Compute every count, sum and balance with code (a script, SQL or a spreadsheet formula over the data), never by mental arithmetic, and keep the computation with the report. When the evidence is in the normalized CSV form, run `scripts/tieout_check.py` and report its numbers.
- The bank's closing balance, after its own roll-forward check, outranks any spreadsheet or Odoo running balance.
- Match on a trusted reference first; fall back to date and amount when at least one side lacks a trusted reference and no reference conflict is involved, in clusters, flagging ties (`references/tie-out-method.md`).
- A line Odoo has and the bank file lacks is reported with its evidence; the user decides what it is.
- Cancelled lines are counted apart and excluded from evidence matching.
- Many unexplained extra lines in one journal (hundreds, across months) point to a clean re-import proposal, not line-by-line corrections.
- A suspense line gets an invoice or bill proposal only after its origin is confirmed as a new sale or purchase; transfers, refunds, loans and payments of existing documents get their own proposal.

## Safety rules

- Production is read-only for this skill. Any production action, including a dump, needs the user's explicit yes for that exact action.
- This skill never creates, posts, resets, cancels, unreconciles or deletes records, or changes schema, in any database, a restore included. Simulating a proposal on a restore belongs to the separate execution procedure.
- No "dry run" on production that writes and rolls back; production previews are read-only queries.
- Bank files, workbooks and dumps never go into Git. Commit scripts only when the user asks.

## Required output

- The workbook (path outside Git) and a short report: per journal, posted, draft and cancelled line counts by status, the three check groups with results, and the gap table (journal, period, direction, amount, lines, data needed).
- Correction proposals with journal impact and the approvals each waits for.
- Open questions for Finance and the accountant, numbered.

Shape of the report: `assets/example-report.md` (synthetic).

## Verification

- Map = Odoo: zero differences in ids, counts and totals for every journal and month.
- The roll-forward lists every bank-account entry without a statement line.
- Every Odoo-vs-bank difference is listed in both directions; none hidden or forced.
- Before reporting, cross-check the numbers: status counts add up to the posted count; posted statement lines + entries without a statement line = ledger movement; opening + movement = closing on both sides; the month-end difference equals the sum of the listed differences. A cross-check that fails means the report is wrong; fix it first.

## References to load

- `references/tie-out-method.md`: always, before step 3.
- `references/classification-rules.md`: always, before step 4.
- `references/schema-notes.md`: before writing any SQL or ORM read; it states what differs by version.
- `references/workbook-layout.md`: before step 6.
- `references/fix-proposals.md`: at step 7, or when the user asks for corrections.

## Failure and escalation

- Connector or database identity does not match production: stop and ask which database is meant.
- Map = Odoo shows a difference: the map is wrong; fix it before reporting anything else.
- A bank file fails its roll-forward: report it as incomplete evidence and ask for a complete file.
- The user asks to execute a correction: hand over the proposal and point to the separate approved procedure; do not execute it from this skill.
