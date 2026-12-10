# Tie-out method

Load before normalizing bank evidence (workflow step 3) and before the check layers (step 5).

## Evidence: one normalized table per journal

| Column | Meaning |
|---|---|
| date | booking date as the bank prints it (not value date, unless the journal uses value date) |
| label | the bank's description lines joined, whitespace and line breaks collapsed |
| reference | bank reference or wallet transaction id, when the file has one |
| amount | signed: + money in, − money out |
| balance | the bank's running balance on that row, when the file has one |
| source | file name + row number, so every row can be traced back |

Typical source shapes:

- **Bank export with header and footer rows** (opening, ledger and available balance at the top, "printed by/on" at the bottom; separate debit and credit columns). Strip header and footer rows; amount = credit − debit. When two files cover one account, the first file's closing balance must equal the second file's opening balance before they are joined.
- **Wallet or card platform export with transaction ids** (often newest first, with a status column). Keep only completed rows, sort by timestamp ascending, use the platform balance column for the check, keep the transaction id as `reference`.

Check each normalized table before using it: recompute the running balance row by row from the opening balance; the difference to the bank's balance column must be 0 on every row. A file that fails this check is not evidence yet: report it.

## Month-end anchor

Use the bank's **closing balance** at the end of the files, and walk back:

    bank balance at month end M = closing balance − sum(amounts of rows dated after M)

Compare it with the Odoo ledger balance of the journal's default (bank) account at month end, posted lines only, cumulative from the first entry.
Do not use running balances from a compiled workbook or from the statement records in Odoo; both drift when lines were edited, deleted or imported twice.

## Two check layers

Report them under separate headings with separate counts. Never sum them into one "OK".

### Layer 1: map = Odoo (internal)

Per journal and month:

- number of statement lines in the map = number of posted statement lines in Odoo;
- sum of the map's amounts = sum of the bank account's posted movement for the month.

Expected: zero differences. A difference means the map's query dropped or double-counted lines. Fix the map; do not report findings until this layer is clean.

### Layer 2: Odoo = bank files (external)

- Per statement line: "On statement file" = Yes / No / n/a (cancelled). Match on (date, amount) with a multiset: each evidence row can be consumed once. Exclude cancelled lines from matching, or a cancelled duplicate takes the real line's evidence and the real line shows as missing.
- Per journal and month: Odoo month-end balance vs the anchored bank balance.
- Per journal and month: count of Odoo lines not on the file, with their sum.

Differences here are **findings**. Typical causes, in the order to check them:

1. lines typed by hand as bank lines for receipts that never hit this account, offset by a monthly manual entry so the balance still ties;
2. a file imported twice, or an old migration import plus a new one;
3. lines dated in the wrong month;
4. the bank file itself is incomplete (missing rows or a missing month): ask for the missing rows, do not edit Odoo to match an incomplete file.

## When the balance ties but lines do not

A month-end balance can tie while individual lines are wrong, because a manual offset entry (Dr a clearing account / Cr bank, or the reverse) cancels the extra lines. Look for entries on the bank account that are not statement lines and whose label or ref says they offset hand-entered or missing items. List them next to the lines they offset.

## Period boundary

Map the locked period in full; show the following month as information only, because its statements are usually incomplete. Month-end checks for the information month are reported but do not block.
