# Classification rules

Load before classifying statement lines (workflow step 4).

Each bank statement line has one journal entry with one liquidity line (the journal's bank account) and one or more counter-lines. Classify the line from its counter-lines, in this order:

| # | Condition | Status | Document(s) column |
|---|---|---|---|
| 1 | the entry is cancelled | Cancelled | the entry |
| 2 | counter-line is on the internal-transfer account and reconciled with a line of another bank journal | Transfer | the other journal's statement line |
| 3 | counter-line is on the internal-transfer account and not reconciled | Transfer open | proposed pair, if any (below) |
| 4 | counter-line is on the outstanding-receipts (or "receipts to match") account and not reconciled | Receipt unmatched | open customer invoices of the same amount and partner, else "waits for accountant" |
| 5 | counter-line is on the suspense account and not reconciled | Suspense | rule-suggested account and confidence; the draft, if one exists |
| 6 | counter-line is reconciled and every linked document is fully paid / reconciled | Matched | the invoice, bill, payment or entry |
| 7 | counter-line is reconciled but a linked document still has a residual | Matched (partial) | the document, with the residual |
| 8 | counter-line is on an account that is neither receivable nor payable nor a clearing account (expense, income, equity, loan) | Matched | the entry itself: the line was classified directly |
| 9 | anything else (open line on receivable or payable, several clearing accounts mixed) | Review | the entry |

Rule 8 matters: without it, every line booked straight to an expense or income account lands in Review and the Review sheet becomes useless.

## Following reconciliations

Follow `account.partial.reconcile` from the counter-line to the other side (debit side and credit side). When the other side is a payment's line, follow the payment to the invoices it pays. Collect move names and ids for the Document(s) column; show several when the match is split.

## Transfer pairing proposal

For each Transfer open line, propose a pair in another bank journal:

- same absolute amount, opposite sign;
- different journal;
- dates within N days (7 is a sensible default; state it in the workbook);
- greedy by smallest date distance, each line used once.

Flag a proposal as ambiguous when two candidates sit at the same distance (common with round amounts). A proposal is information only; it links nothing.

## Suspense rules

Suggested accounts come from keyword rules on the label (vendor names, "salary", "rent", card merchant names) with a confidence of high / medium / low. Keep the rules in the project, not in this skill. Block a suggestion when the money moves against the account type (money in suggested to an expense account, money out to an income account).

## Wallet labels with codes only

Wallet and card platforms often put only a transaction code in the label. Keep the code (it is the key to the platform export) and group the workbook by code; the partner stays unknown until the full export arrives.

## What not to classify

Lines after the period end are shown with Period = "<month> (info)". Entries on a cash clearing account that have no statement line get their own sheet, as the reverse side of the map.
