# Proposal: `odoo-bank-statement-tieout` skill (DRAFT for discussion)

Status: phase 1 built and revised after the Codex review of 2026-12-10 (twenty Codex reviews, then OMP review PASS; see §13 to §33); phases 2-4 pending. Author harness: Claude Code. Date: 2026-12-10.
Source work: a real multi-month bank close on an Odoo 20 CE database (details stay in that project repo; nothing client-specific is copied here).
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
  - "tie out our bank journals Jan-Oct against the bank statements"
  - "map every bank statement line to the invoice or entry behind it"
  - "why does the bank suspense account still have 500 lines"
  - "find statement lines in Odoo that are not on the bank file"
  - "prepare draft invoices/bills for the lines still on suspense"
  - "our wallet journal has more lines than the platform export"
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
risk_class: read-only          # revised after review (§13): proposals only, execution is a separate procedure
output_contract: map workbook (sheet per journal, summary/checks, how-to EN + optional local language, decision column), tie-out report, fix scripts with dry-run output
```

## 5. Workflow the skill will teach (ordered)

1. **Discover.** Version/edition (`odoo-context-discovery`). Confirm the connector or DB is the right one: compare company, journal codes, max move id with what the user calls production. (Lesson: an MCP instance named "*-prod" pointed at an older, different database.)
2. **Get a faithful copy.** Ask before touching production in any way, a dump included. Dump → restore as a new local DB so ids equal production (prod URL and local URL use the same id). If the local Odoo core is older than production's schema, add missing columns on the copy only, or read with plain SQL; never upgrade modules on the only copy.
> Superseded: steps 5 and 7 below describe the first draft. The current workflow is in `skills/odoo-bank-statement-tieout/SKILL.md` (read-only, proposals only; see §13 and §14).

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
    tie-out-method.md              # closing-balance anchor, two-layer checks, evidence normalization (bank xls with header rows, card/wallet CSV)
    fix-proposals.md               # correction proposal contract (revised, §13)
    odoo-17.md, odoo-18.md, odoo-19.md, odoo-20.md   # schema notes: account code storage, statement line fields, reconcile tables (verify from source)
    workbook-layout.md             # sheets, columns, decision values, bilingual how-to text (EN + ID template)
  scripts/                         # phase 2 only, see §9
  assets/
    howto-en.md, howto-id.md       # copy-ready how-to text
evals/trigger/odoo-bank-statement-tieout.yaml     # ≥ 9 should / ≥ 8 should-not, near misses
evals/outcome/bank-tieout-20/                     # synthetic fixture (see §8)
docs/proposals/odoo-bank-statement-tieout-PLAN.md # this file
```

Frontmatter: `status: experimental`, `risk: read-only` (revised, §13), `versions` limited to what the evals prove (start: `20.0` community; 17–19 and enterprise as "unverified" notes until fixtures pass).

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

| Kind of source fact | In the skill |
|---|---|
| Account codes of the source chart | Roles only: cash-without-statement, outstanding receipts, internal transfer, suspense, other clearing; the user maps codes |
| Bank names, account numbers, client names, amounts | Never copied; synthetic examples only |
| Source file layouts | "Bank export with header/footer rows" and "wallet/card export with transaction ids" patterns |
| Hosting and deployment details | Generic: production host, container and DB name come from the project's own docs |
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

## 13. Cross-harness review (Codex, 2026-12-10) and changes made

Verdict CHANGES: 3 blockers, 7 majors, 2 minors. Resolved in the revision:

- **Scope:** the skill is now `risk: read-only`. It writes correction proposals (journal impact, side effects such as removed exchange-difference or cash-basis entries, approvals) and never executes them; `references/fix-scripts.md` became `references/fix-proposals.md`. Execution is a separate procedure with `odoo-deployment-operations`: authorization bound to target and record list, restored-backup proof, lock-date and audit-trail checks, rollback trigger.
- **No write-and-rollback "dry run" on production;** previews there are read-only, simulations only on an isolated, neutralized restore.
- **Sanitization:** the generalization table no longer names source-project facts.
- **Checks:** three groups: map = Odoo on the same status population (posted and cancelled apart), bank-account roll-forward listing entries without a statement line, and a two-way Odoo = bank files list with reference-first matching and ambiguous groups; each bank file passes `opening + movements = closing` first; foreign-currency journals use `amount_currency`.
- **Schema notes:** ORM first in an approved company context; `code_store` keyed by the root company (18-20), plain `code` on 17; SQL filtered by verified company, journal and account ids with parameters and date bounds; liquidity split taken from Odoo's own method; 17.0 link format.
- **Classification:** residual checked on both sides for partial matches; transfer pairs need the same currency or are flagged FX; suspense lines get an invoice or bill proposal only after the origin is confirmed; dedup key per company and statement line.
- **Standard first:** workflow step 0 checks Odoo's own statement and reconciliation reports before custom extraction.
- **Evals:** synthetic input fixture separated from the answer; outcome cases assert two-way ids, posted/cancelled split, roll-forward offset, ambiguous match, refusal to execute in production, and a stop on an incomplete bank file; 3 trigger cases added (audit plus production mutation, two near misses).
- **Portability:** runtime use is marked untested on Codex, OMP and Hermes in the frontmatter; smoke test per harness after the pin bump.

## 14. Codex re-review (2026-12-10) and changes made

Verdict CHANGES: 1 blocker, 5 majors, 2 minors. Resolved:

- **No writes at all:** the skill changes no records or schema in any database, a restore included; simulation moved to the separate execution procedure; the "add columns to load the ORM" advice was removed; the first-draft workflow in §5 is marked superseded.
- **Reference matching:** unique reference with equal amount and currency only; repeated or conflicting references are reported as conflicts; date-and-amount fallback only without a comparable reference.
- **Partial links:** "reconciled" means linked through `account.partial.reconcile`, residuals compared in the line currency, partial before the clearing rules.
- **Balance basis:** the whole bank account for the verified company, including entries posted from other journals; currency checked before summing `amount_currency`.
- **Evidence coverage:** besides the roll-forward, the file's dates must cover the period and consecutive files must join; Odoo lines after a file's last date are "not covered".
- **Evals:** separate incomplete bank file for case `-002`; cancelled total shown in the example report; the draft-request trigger case is a boundary case (proposals, no records).

Not added: an outcome case for a partly linked clearing line (the synthetic fixture has none); worth adding with phase 2.

## 15. Codex third review (2026-12-10) and changes made

Verdict CHANGES: 1 blocker, 4 majors. Resolved:

- **Restore as input:** the skill does not restore; an isolated restore (mail, crons and integrations off before any Odoo process starts) or approved exports are prepared outside it after the user's yes, and the skill stops at evidence collection without them. Reads go through `odoo shell` or SQL only.
- **Coverage:** a bank file must state its statement period, or Finance confirms it in writing; row dates do not prove coverage. New workbook value "Not covered"; how-to text explains Ambiguous and Not covered. Fixture files now carry a statement period header.
- **References:** same reference with different amount or currency is a conflict; different trusted references never match on date and amount; fallback only when one side lacks a trusted reference.
- **FX residuals:** `amount_residual_currency` and the partial's currency amounts are checked on both sides, each rounded to its currency.
- **Currency basis:** `currency_id` is checked on every posted line of the bank account in the main method; a mixed basis makes the month-end balance "unverified".

## 16. Codex fourth review (2026-12-10) and changes made

Verdict CHANGES: 3 majors, no blocker. Resolved:

- **Fallback groups:** a (date, amount, currency) group present on one side only is a gap, not ambiguous; pairs with differing trusted references are removed before grouping.
- **Balance scope:** bank and ledger scopes must match; journals for different bank accounts sharing one ledger account are compared as a sum, and per-journal comparisons are "unverified" unless attribution is proven.
- **Independent ledger in the fixture:** `odoo_bank_account_ledger.csv` holds every posted line on the bank account; case `-001` checks the roll-forward against it (movement 4,150.00, closing 5,150.00).

## 17. Codex fifth review (2026-12-10) and changes made

Verdict CHANGES: 2 majors. Resolved:

- **Fallback groups:** a group matches only if a full one-to-one pairing with allowed pairs exists; leftovers in every pairing are gaps, undecidable pairings are ambiguous.
- **Example proposal:** the bank-fee proposal shows its journal impact and all three approvals (Finance, accountant, owner).

Fixture totals rechecked by the reviewer: ledger movement 4,150.00, ledger closing 5,150.00, complete bank file 4,820.00, incomplete file recomputed 4,900.00.

## 18. Codex sixth review (2026-12-11) and changes made

Verdict CHANGES: 2 majors. Resolved:

- **Differing references:** they cannot pair with each other but may still pair with a line without a reference; gaps are set only after all allowed pairs are tried.
- **Double booking:** before proposing to add a bank row Odoo lacks, every posted item on the bank account is searched; an existing or candidate entry holds the proposal. The example report shows the search.

## 19. Codex seventh review (2026-12-11) and changes made

Verdict CHANGES: 2 majors. Resolved:

- **Combined entries:** the double-booking search also looks for combined or split entries that could include the missing row.
- **Cut-off:** a pair matched across months is reported as a cut-off difference with both dates; those months are not OK until explained.

## 20. Codex eighth review (2026-12-11) and changes made

Verdict CHANGES: 2 majors. Resolved:

- **Period boundary:** evidence for the month before is required too; unpaired lines near the boundary without neighbouring evidence are "cut-off unverified", not gaps.
- **Formula injection:** text from bank files and Odoo goes into the workbook as explicit text cells; formulas and hyperlinks only from values the map produced.

## 21. Codex ninth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: after same-date matching, unpaired lines and rows across the whole evidence window are paired on signed amount and currency within a stated date window (date difference, or cut-off across a month end; several candidates are ambiguous). Outcome case `-003` covers a deposit without a reference crossing a month end.

## 22. Codex tenth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: same-date and date-window matching are one step over clusters (same signed amount and currency, dates chained within the window); a cluster is decided as a whole before any pair is locked, paired in date order when counts are equal, otherwise ambiguous. Outcome case `-004` covers two deposits where same-date-first matching would create two false gaps.

## 23. Codex eleventh review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: each pair must fall within the window, and when another complete pairing would move an item across a month end, the cluster is ambiguous for cut-off instead of matched. Outcome case `-005` covers same-amount deposits on both sides of a month end.

## 24. Codex twelfth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: without the neighbouring month's evidence, every line within the date window of the boundary is "cut-off unverified", paired ones included. Outcome case `-006` covers a month-end pair with the next month not yet delivered.

## 25. Codex thirteenth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: the "cut-off unverified" rule covers both sides (Odoo lines and bank rows) and keeps such items off both gap lists; case `-006` now includes a bank-only month-end row.

## 26. Codex fourteenth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: draft statement lines are counted apart; a bank row that pairs only with a draft line is "not posted", and the month is not OK until drafts are posted or explained. Outcome case `-007` covers two offsetting drafts.

## 27. Codex fifteenth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: every counter-line is classified on its own and the statement line takes the least settled status, with the open part shown. Outcome case `-008` covers a vendor payment split with a bank fee.

## 28. Codex sixteenth review (2026-12-11) and changes made

Verdict CHANGES: 2 majors. Resolved: the decision rule in SKILL.md now matches the detailed fallback rule (one side without a trusted reference); every bank-account entry without a statement line needs an evidenced explanation before the month is OK, even when entries net to zero (outcome case `-009`).

## 29. Codex seventeenth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: a bank row supports only one posting on the bank account; a row already matched to a statement line cannot also explain an entry without one (possible double booking). Case `-009` covers it.

## 30. Codex eighteenth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: in clusters with more than one item per side, labels are compared; repeated labels on one side against different labels on the other are a possible duplicate and keep the cluster ambiguous. Outcome case `-010`. Not adopted: marking every multi-item same-day cluster ambiguous, which would flag routine identical items (recurring fees) without a signal of error.

## 31. Codex nineteenth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved with a general rule instead of another special case: every date-and-amount pair is checked against its labels; labels that point to different counterparties or transactions, or an Odoo label that repeats a transaction already paired by reference, make the pair "ambiguous (label mismatch)". Case `-010` has the one-reference variant.

## 32. Codex twentieth review (2026-12-11) and changes made

Verdict CHANGES: 1 major. Resolved: unpaired items with a trusted reference are "cut-off unverified" anywhere in the period while the other side's neighbouring-month evidence is missing, because reference matching has no date window. Case `-006` has the variant.

## 33. OMP review (2026-12-11) while Codex was at its usage limit

Codex's 21st review was cut off by its usage limit (until 2026-12-13 21:08) before a verdict; it surfaced CRLF line endings in the ledger fixture, fixed. OMP then reviewed read-only (no verdict line returned), 2 majors:

- **Pattern B preconditions (adopted):** before proposing to cancel a line and its offset, the reconciliation and the exact counterpart are traced and the per-entry account movements shown; otherwise the finding is reported without a cancellation proposal.
- **Example arithmetic (rejected as stated, clarified):** the reviewer read the MISC credit to bank as raising the bank balance; a credit to an asset account lowers it, so the example's net-zero bank impact was right. The example now shows the impact per entry and the trace.

OMP second review (2026-12-11, read-only, on commit 72517f4, asked to recompute arithmetic from the fixture): **VERDICT: PASS**, no blocker or major findings. The branch is ready for Milzam's merge decision. A Codex re-check can follow after its limit resets (2026-12-13 21:08).
