# Classification rules

Load before classifying statement lines (workflow step 4).

Each bank statement line has one journal entry with a liquidity part and one or more counter-lines; take that split from Odoo's own method on the target version (see `schema-notes.md`). Classify **each** counter-line with the rules below, then give the statement line the least settled status among them, in this order: Review, Suspense, Receipt unmatched, Transfer open, Matched (partial), Transfer, Matched. Show the open part and its amount in the Document(s) column. A split line (bank fee on an expense account plus an open payable) is therefore Review, not Matched. Rules, per counter-line:

| # | Condition | Status | Document(s) column |
|---|---|---|---|
| 1 | the entry is cancelled | Cancelled | the entry |
| 2 | ambiguous liquidity split, or counter-lines on several clearing accounts | Review | the entry |
| 3 | counter-line on the internal-transfer account, fully reconciled with a line of another bank journal | Transfer | the other journal's statement line |
| 4 | counter-line on the internal-transfer account, not fully reconciled | Transfer open | proposed pair, if any (below) |
| 5 | counter-line on the outstanding-receipts (or "receipts to match") account, not fully reconciled | Receipt unmatched | open customer invoices of the same amount and partner, else "waits for accountant" |
| 6 | counter-line on the suspense account, not reconciled | Suspense | rule-suggested account and confidence |
| 7 | counter-line reconciled, and a residual remains on the counter-line itself or on any linked document | Matched (partial) | the documents, with the residual |
| 8 | counter-line reconciled, no residual on either side | Matched | the invoice, bill, payment or entry |
| 9 | counter-line on an account that is neither receivable, payable nor clearing (expense, income, equity, loan) | Matched | the entry itself: the line was classified directly |
| 10 | anything else (open line on receivable or payable) | Review | the entry |

"Reconciled" in rules 3 to 8 means linked through `account.partial.reconcile`, not the `reconciled` flag: Odoo sets that flag only when the residual is zero in both company and line currency, so a partly linked line has the flag off. Apply rule 7 before the clearing rules 4 to 6 when a clearing counter-line already has a partial link, and check both residuals on each side, `amount_residual` (company currency) and `amount_residual_currency` (line currency), each rounded to its currency.

Status describes the Odoo side only (how the line is booked and linked). Whether the line is on the bank file goes in the "On statement file" column and the gap table, never into the status: a line reconciled with its invoice but missing from the bank file stays Matched, with "On statement file = No".

Rule 9 matters: without it, every line booked straight to an expense or income account lands in Review and the Review sheet becomes useless. Rule 7 checks the residual on both sides (`amount_residual` of the counter-line and of the linked documents); a counter-line can be partly reconciled while the document looks paid.

## Following reconciliations

Follow `account.partial.reconcile` from the counter-line to the other side (debit side and credit side). When the other side is a payment's line, follow the payment to the invoices it pays. Collect move names and ids for the Document(s) column; show several when the match is split.

## Transfer pairing proposal

For each Transfer open line, propose a pair in another bank journal:

- same absolute amount in the same currency, opposite sign (between journals in different currencies, compare in company currency and mark the pair "FX, check rate");
- different journal of the same company;
- dates within N days (7 is a sensible default; state it in the workbook);
- greedy by smallest date distance, each line used once.

Flag a proposal as ambiguous when two candidates sit at the same distance (common with round amounts). A proposal is information only; it links nothing.

## Suspense suggestions

Suggested accounts come from keyword rules on the label (vendor names, "salary", "rent", card merchant names) with a confidence of high / medium / low. Keep the rules in the project, not in this skill. Block a suggestion when the money moves against the account type (money in suggested to an expense account, money out to an income account). Before any invoice or bill is proposed, check that the line is not a transfer, refund, loan movement or payment of an existing document (`fix-proposals.md`, pattern A).

## Wallet labels with codes only

Wallet and card platforms often put only a transaction code in the label. Keep the code (it is the key to the platform export) and group the workbook by code; the partner stays unknown until the full export arrives.

## What not to classify

Lines after the period end are shown with Period = "<month> (info)". Entries on a cash clearing account that have no statement line get their own sheet, as the reverse side of the map.
