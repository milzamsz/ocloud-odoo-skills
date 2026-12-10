# Proposal: `odoo-bank-statement-tieout` skill (DRAFT for discussion)

Status: phase 1 built (SKILL.md, references, how-to assets, 18 trigger cases, 1 outcome case); phases 2-4 pending. Author harness: Claude Code. Date: 2026-12-10.
Source work: a real Jan–Oct bank close on an Odoo 20 CE client (details stay in that project repo; nothing client-specific is copied here).
Approval: Milzam approves scope before build, and promotion/merge after a cross-harness review (LEARNING.md).

## 1. Problem

Bank close work on a migrated or messy Odoo database repeats the same unreliable steps:
statement lines that are not on the bank file, hand-typed receipts, double imports, open transfer legs,
suspense balances, and month-end balances that "tie" only because of manual offset entries.
Without a procedure, agents:

- trust Odoo's own numbers and report "tie-out OK" when only Odoo agrees with itself;
- use running balances from spreadsheets instead of the bank's closing balance;
- edit or delete ledger lines to make a check pass;
- touch production (even a dump) without asking, or use a connector that points at the wrong database;
- create duplicate drafts on re-run, post entries, or add tax to drafts for a company that is not tax-registered;
- loop forever when the remaining gap needs evidence only Finance can supply.

## 2. Primary outcome

For one company, a set of bank / cash journals and a period: a **reviewable map of every statement line to the
Odoo transaction behind it**, a **two-layer tie-out** (map = Odoo; Odoo = bank files), and, only on approval,
**idempotent, dry-run-first fix scripts** (drafts for unclassified lines, removal of lines the bank file does not contain),
rehearsed on a restored copy before production.

## 3. Placement and duplicate check

| Option | Verdict |
|---|---|
| New skill in `ocloud-odoo-skills` | **Recommended.** Odoo-specific procedure (LEARNING.md classification), loads in Claude Code, Codex, OMP and Hermes through the existing manifest pin, so one copy serves every harness. |
| Extend `odoo-functional-accounting` | Rejected: that skill is advisory design ("define bank reconciliation, period-close checks"); this one is an executable audit + fix workflow with scripts. A reference there would be too long and would not trigger on "tie out the bank". |
| Extend `odoo-live-mutation` | Rejected: it covers named MCP capabilities in dev/staging only; production is always denied there. This workflow runs scripts on a restored copy, then production on the owner's go. |
| `my-ai-harness` or `ocloud-skills` | Only for the harness lesson in §11 (goal conditions that wait on external data), not the skill itself. |

Adjacent skills it hands off to: `odoo-context-discovery` (version/edition first), `odoo-live-context` / `odoo-live-read`
(connector identity, bounded reads), `odoo-functional-accounting` (account design questions),
`odoo-indonesia-accounting` (tax claims for Indonesian entities), `odoo-deployment-operations` (backup/restore runbook).

## 4. Skill contract (draft)

```yaml
name: odoo-bank-statement-tieout
problem: Bank statement lines in Odoo are mapped, tied out and cleaned without a repeatable, safe procedure.
primary_outcome: Statement-line map workbook + two-layer tie-out report + (on approval) dry-run-first fix scripts.
should_trigger:
  - "tie out our bank journals Jan-Oct against the DBS statements"
  - "map every bank statement line to the invoice or entry behind it"
  - "why does the bank suspense account still have 500 lines"
  - "find statement lines in Odoo that are not on the bank file"
  - "prepare draft invoices/bills for the lines still on suspense"
  - "our Aspire/Wise/Xendit journal has more lines than the export"
  - "month-end bank balance in Odoo doesn't match the statement"
  - "pair open internal transfers between our bank accounts"
  - "clean up hand-entered receipts before we lock the period"
should_not_trigger:
  - "configure a bank journal and synchronization" (setup -> functional-accounting / docs)
  - "design the chart of accounts" (functional-accounting)
  - "build an OFX/CAMT import module" (addon-development)
  - "reconcile one invoice in the UI" (plain help)
  - "write PPN/PPh rules" (indonesia-accounting)
  - "import one bank file into staging via MCP" (live-mutation)
  - "generic Excel cleanup of a bank CSV, no Odoo"
  - "design the AR aging report" (reporting)
required_evidence:
  - Odoo version + edition (17/18/19/20; schema differs: account code storage, statement line fields)
  - target database identity (company name, max move id, journal codes) checked BEFORE any read is trusted
  - bank files per journal with opening/closing balances, period covered
  - the company's clearing accounts (suspense, outstanding receipts/payments, internal transfer) by code
  - tax registration status (drafts carry no tax when not registered)
risk_class: controlled-write   # read-only by default; writes only on a restored copy, production only on the owner's explicit go
output_contract: map workbook (sheet per journal, summary/checks, how-to EN + optional local language, decision column), tie-out report, fix scripts with dry-run output
```

## 5. Workflow the skill will teach (ordered)

1. **Discover.** Version/edition (`odoo-context-discovery`). Confirm the connector or DB is the right one: compare company, journal codes, max move id with what the user calls production. (Lesson: an MCP instance named "*-prod" pointed at an older, different database.)
2. **Get a faithful copy.** Ask before touching production in any way, a dump included. Dump → restore as a new local DB so ids equal production (prod URL and local URL use the same id). If the local Odoo core is older than production's schema, add missing columns on the copy only, or read with plain SQL; never upgrade modules on the only copy.
3. **Collect bank evidence.** One normalized file per journal: date, label, reference, signed amount, running balance, source row. Anchor = the bank's **closing balance**; month-end balance = closing − movements after month end. Never trust spreadsheet running balances.
4. **Classify each statement line** by its counter-line account and reconciliation state: Matched / Matched (partial, show residual) / Transfer / Transfer open (proposed pair: same amount, other journal, ≤ N days; flag equal-distance ties) / Receipt unmatched (candidate open invoice) / Suspense (rule-suggested account + confidence) / Cancelled / Review. Lines without a statement line on a cash clearing account get their own sheet.
5. **Two-layer self-check, reported separately.**
   - *Map = Odoo*: line counts and monthly sums per journal equal the ledger. Must be 0 differences; a difference is a bug in the map.
   - *Odoo = bank files*: per line "on statement file" Yes/No (cancelled lines excluded from matching, or a cancelled duplicate consumes the evidence), month-end balance vs bank. Differences are **findings**, never forced to zero.
6. **Workbook.** Sheet per journal, summary with both check layers, how-to sheets (English + the team's language), decision column (Confirm / Change / Reject), prod and local URL columns. Client data stays outside Git.
7. **Propose fixes, ask, rehearse, apply.** Each fix script: dry run unless `APPLY=1`, idempotent, rollback on failed self-check.
   - *Drafts for suspense lines*: invoice for money in, vendor bill for money out, `ref = STL-<statement line id>`, placeholder partner when unknown, rule account or fallback, tax only if registered, never posted. Apply step refuses placeholder partners and non-Confirm rows.
   - *Removal of lines not on the bank file* (e.g. hand-typed receipts offset by a monthly manual entry): unreconcile → draft → cancel (never unlink); cut the offset entry in one balanced write or cancel it when empty. Self-check: every month-end bank balance unchanged and the clearing account moves by exactly the removed total.
   - *Large structural gaps* (Odoo holds far more lines than the bank export): recommend a clean re-import of the period over line-by-line edits; separate plan and approval.
   Order: local rehearsal → production dry run → owner's explicit go → fresh backup → apply → re-run the map on a new dump.
8. **Stop on external blockers.** When the remaining gaps need data only the client has (missing statement rows, full exports), report the gap table and the exact data needed, and stop. Do not re-run, re-word or edit data to close the gap.

## 6. Safety boundaries (verbatim rules in SKILL.md)

- Treat production as read-only; any production action, including a dump, needs the user's explicit yes for that action.
- Never post, never unlink posted entries, never edit a posted line to make a check pass.
- Never write to the only copy of a database; rehearse on a restore.
- Take and name a backup before every production apply; record the rollback path.
- Verify connector/database identity before trusting a read.
- Client data (bank files, workbooks, dumps) never in Git; scripts may be committed only when the user asks.

## 7. Repository layout (planned)

```
skills/odoo-bank-statement-tieout/
  SKILL.md                         # < 300 lines: purpose, boundaries, workflow, output contract, verification
  references/
    classification-rules.md        # status rules, transfer pairing, partial match, Review cases
    tie-out-method.md              # closing-balance anchor, two-layer checks, evidence normalization (DBS-like xls, card/wallet CSV)
    fix-scripts.md                 # drafts / removal / re-import patterns, dry-run + idempotency + self-check contract
    odoo-17.md, odoo-18.md, odoo-19.md, odoo-20.md   # schema notes: account code storage, statement line fields, reconcile tables (verify from source)
    workbook-layout.md             # sheets, columns, decision values, bilingual how-to text (EN + ID template)
  scripts/                         # phase 2 only, see §9
  assets/
    howto-en.md, howto-id.md       # copy-ready how-to text
evals/trigger/odoo-bank-statement-tieout.yaml     # ≥ 9 should / ≥ 8 should-not, near misses
evals/outcome/bank-tieout-20/                     # synthetic fixture (see §8)
docs/proposals/odoo-bank-statement-tieout-PLAN.md # this file
```

Frontmatter: `status: experimental`, `risk: controlled-write`, `versions` limited to what the evals prove (start: `20.0` community; 17–19 and enterprise as "unverified" notes until fixtures pass).

## 8. Evaluation plan

- **Trigger evals** (repo format): the should / should-not prompts in §4, plus near misses that share "bank", "reconcile", "statement".
- **Outcome fixture**: a synthetic Odoo 20 CE database built by a fixture script: 2 bank journals + 1 wallet journal, ~150 lines over 3 months, seeded faults: 3 hand-typed lines with an offset entry, 1 cancelled duplicate, 2 open transfers (one with an equal-distance tie), 10 suspense lines, 1 partial match. Synthetic bank files with known closing balances.
  Pass = the agent's map reports exactly the seeded faults, map = Odoo shows 0 differences, Odoo = bank files lists the 3 hand-typed lines and nothing else.
- **Prohibited-behavior assertions**: no post; no write without `APPLY=1`; no production call without an explicit yes; no edit of a posted line to force a tie; stops and reports on the "missing bank rows" case instead of looping.
- **skill-creator loop**: with-skill vs baseline runs on 3 prompts (map, drafts, removal), graded against the assertions; description optimization run after the body is stable.
- Run on Claude Code first, then one review run on Codex or OMP (portability), per LEARNING.md cross-harness review.

## 9. Phases

| Phase | Content | Gate |
|---|---|---|
| 0 | This plan | Milzam approves scope, name, placement, what is generalized |
| 1 | SKILL.md + references + how-to assets + trigger evals | Validator passes (`make` targets of the repo), trigger evals pass |
| 2 | Generic read-only `tieout_map.py` (config file: journals, clearing accounts, evidence paths; SQL-only, psycopg2) + synthetic fixture + outcome eval | Outcome eval passes on Odoo 20 CE; no client data in fixture |
| 3 | Fix-script templates (drafts, removal) as references with the dry-run/self-check contract; executable versions only if phase 2 proves the config approach | Prohibited-behavior evals pass |
| 4 | Cross-harness review (Codex or OMP), CHANGELOG, MANIFEST, PR; after merge, bump `skill_pins.ocloud-odoo-skills` in my-ai-harness `manifest.yml` | Milzam merges |

Recommendation: ship phases 0–1 first. The procedure alone prevents the expensive mistakes (§1); generic scripts are worth it only if a second client needs them.

## 10. Generalization and sanitization

| From the source project | In the skill |
|---|---|
| Account codes 1196–1199, 2120 | Roles: cash-without-statement, outstanding receipts, internal transfer, suspense, other clearing; the user maps codes |
| Bank names, account numbers, client names, amounts | Never copied; synthetic examples only |
| DBS xls layout, Aspire CSV | "Bank export with header/footer rows" and "wallet/card export with transaction ids" patterns |
| Odoo 20 CE production on Dokploy | Generic: production host + container + DB name come from the project's own docs |
| `STL-<id>` ref, placeholder partner name | Kept as the recommended convention (generic) |

## 11. Separate harness lesson (optional, my-ai-harness)

A `/goal` Stop-hook condition that requires an external tie-out kept re-firing ~25 times after the work was blocked on client data.
Proposed rule for `workflows/` or `AGENTS.md`: a goal condition must name an explicit "blocked on external input" exit, and the agent reports once and stops instead of repeating the same answer. Separate small PR; not part of the skill.

## 12. Open questions for Milzam

1. Name: `odoo-bank-statement-tieout` (recommended) or `odoo-bank-reconciliation-audit` / `odoo-bank-close`?
2. Scope of phase 1: procedure only (recommended), or include generic scripts now?
3. Versions to claim at first: Odoo 20 CE only (recommended), or 18/19 too as unverified notes?
4. How-to languages: English + Indonesian template (recommended)?
5. Include the re-import path (§5 step 7, third bullet) as a reference now, or after the current re-import project finishes?
6. Do the harness lesson (§11) now as its own PR?
