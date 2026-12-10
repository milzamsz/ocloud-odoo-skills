# Workbook layout

Load before building the workbook (workflow step 6). The workbook is client data: write it outside Git (for example in a Git-ignored folder of the project).

## Sheets

1. **Summary** (first): per journal the posted, draft and cancelled line counts by status; then the three check groups (Map = Odoo, Roll-forward, Odoo = bank files) as separate tables with columns Area, Check, Expected, Got, Result (OK / DIFF for the internal checks, OK / GAP for the bank files); then the database name, cut-off date and counts of info-only lines.
2. **One sheet per journal**, named `<code> <bank> <account>`.
3. **Bank rows not in Odoo**: evidence rows no statement line matched, with source file and row.
4. **Entries without a statement line** on the bank and cash clearing accounts (roll-forward list), when any exist.
5. **How to use (EN)** and **How to use (<team language>)**: copy from `assets/howto-en.md` and `assets/howto-id.md`, adjusted to the journals and accounts of the project.

## Journal sheet columns

| Column | Content |
|---|---|
| Period | `Jan-Oct` style for the locked period, `<month> (info)` after it |
| Date, Label, Amount, Running balance | from the statement line |
| On statement file | Yes / No / Ambiguous / Not covered / Date difference / Cut-off / Cut-off unverified / Not posted (draft) / n/a (cancelled) |
| Status | see classification rules |
| Document(s) | linked move names; proposed pairs and proposed documents marked as proposals |
| Partner, Account, Confidence, Residual | as applicable |
| Statement line id, Move id | for scripts |
| Prod URL, Local URL | link to the move; format by version in `schema-notes.md` |
| DECISION | empty for Finance: Confirm / Change / Reject (data validation list) |
| Note | free text, required when DECISION = Change |

Write every value that comes from a bank file or from Odoo text fields (labels, references, partner names) as an explicit text cell, so a value starting with `=`, `+`, `-` or `@` is never stored as a formula. Build formulas and hyperlinks only from values the map produced itself (ids, base URLs).

Freeze the header row, filter on every column, colour Status and "On statement file = No". Sort by date, then statement line id.

## Re-runs

The map reads data only and is rebuilt from scratch each run. Keep the previous workbook when Finance has already filled DECISION, and carry the decisions over by statement line id; never overwrite a filled workbook silently.
