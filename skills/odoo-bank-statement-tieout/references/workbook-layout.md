# Workbook layout

Load before building the workbook (workflow step 6). The workbook is client data: write it outside Git (for example in a Git-ignored folder of the project).

## Sheets

1. **Summary** (first): per journal the line counts by status; then both check layers as separate tables with columns Area, Check, Expected, Got, Result (OK / DIFF for layer 1, OK / GAP for layer 2); then the database name, cut-off date and counts of info-only lines.
2. **One sheet per journal**, named `<code> <bank> <account>`.
3. **Entries without a statement line** on the cash clearing account (reverse side of the map), when any exist.
4. **How to use (EN)** and **How to use (<team language>)**: copy from `assets/howto-en.md` and `assets/howto-id.md`, adjusted to the journals and accounts of the project.

## Journal sheet columns

| Column | Content |
|---|---|
| Period | `Jan-Oct` style for the locked period, `<month> (info)` after it |
| Date, Label, Amount, Running balance | from the statement line |
| On statement file | Yes / No / n/a (cancelled) |
| Status | see classification rules |
| Document(s) | linked move names; `DRAFT <name>` for drafts; proposed pairs marked as proposals |
| Partner, Account, Confidence, Residual | as applicable |
| Statement line id, Move id | for scripts |
| Prod URL, Local URL | `<base>/odoo/account.move/<move id>` |
| DECISION | empty for Finance: Confirm / Change / Reject (data validation list) |
| Note | free text, required when DECISION = Change |

Freeze the header row, filter on every column, colour Status and "On statement file = No". Sort by date, then statement line id.

## Re-runs

The map is read-only and rebuilt from scratch each run. Keep the previous workbook when Finance has already filled DECISION, and carry the decisions over by statement line id; never overwrite a filled workbook silently.
