# Example tie-out report (synthetic)

Synthetic data; no real company. Shape of the short report the skill requires, built from the synthetic input kept with the repository's outcome evals.

Database: `example_restore` (restore of a production dump, identity checked). Journal BNK1 (Bank A 001, USD, company currency). Period: Feb 2025. Opening balance 1,000.00 on both sides.

## Lines by status (posted; cancelled counted apart)

| Journal | Posted | Matched | Partial | Transfer | Transfer open | Receipt unmatched | Suspense | Review | Cancelled |
|---|---|---|---|---|---|---|---|---|---|
| BNK1 | 10 | 6 | 0 | 0 | 0 | 2 | 1 | 1 | 1 |

Review: line 110 (−150.00, open payable line, no bill linked).

## 1. Map = Odoo

Ids, counts and totals equal Odoo's statement-line population: 10 posted (sum 8,650.00), 1 cancelled (line 107, +2,000.00, excluded from ledger movement and from bank matching). OK.

## 2. Roll-forward of the bank account

Ledger movement from the bank-account extract (all journals): 4,150.00 (closing 5,150.00). Posted statement lines 8,650.00 + entries without a statement line −4,500.00 = 4,150.00. OK.
Entry without a statement line: MISC/2025/02/0007 "Receipts entered by hand not on the bank", Dr outstanding receipts / Cr bank 4,500.00.

## 3. Odoo = bank files

Bank file roll-forward: 1,000.00 + 3,820.00 = 4,820.00, OK.

| Direction | Lines / rows | Amount | Note |
|---|---|---|---|
| In Odoo, not on the bank file | statement lines 104, 105, 106 | +4,500.00 | labels "C-17 … C-19 - INV/…", no bank row; offset by MISC/2025/02/0007 |
| On the bank file, not in Odoo | row 7, ref R-2009 | −80.00 | monthly account fee not imported |
| Ambiguous | lines 108, 109 vs row 6 | +250.00 ×2 in Odoo, ×1 on file | same date and amount, no reference |
| Month-end balance | Odoo 5,150.00 vs bank 4,820.00 | +330.00 | = 250.00 (second deposit) + 80.00 (fee); lines 104–106 and the offset net to zero |

The cancelled line 107 (duplicate of 103) is excluded from matching.

## Correction proposals (none executed)

1. Lines 104–106: Finance confirms whether these receipts reached another account. If not on any account: undo their reconciliation, cancel the three entries, cancel MISC/2025/02/0007. Traced: lines 104–106 reconcile only with INV/2025/0013–0015, which no bank row pays; MISC/2025/02/0007 is on outstanding receipts for the same 4,500.00 in February and its label names these receipts. Journal impact per entry: cancelling lines 104–106 reverses Dr bank 4,500.00 / Cr receivable 4,500.00 (bank −4,500.00, receivables +4,500.00, invoices open again); cancelling MISC/2025/02/0007 reverses Dr outstanding receipts 4,500.00 / Cr bank 4,500.00 (bank +4,500.00, outstanding receipts −4,500.00). Net: bank 0. Approvals: Finance, accountant, owner; the execution procedure simulates it on a restore first.
2. Row 7: no posted item on the bank account (any journal, 20–28 Feb) carries −80.00, so propose adding the fee. Journal impact: Dr bank charges expense 80.00 / Cr Bank A 001 80.00. Approvals: Finance confirms the fee, the accountant approves the account, the owner authorizes production.
3. Lines 108/109: ask the bank whether a second 250.00 deposit exists; no proposal until it answers.
4. Line 111 (suspense, +900.00, "INCOMING TRANSFER 7781"): origin unknown; no invoice proposed until Finance confirms it is a new sale and not a transfer, refund or loan.

## Open questions

1. Finance: did the receipts on lines 104–106 reach another account?
2. Bank: is there a second 250.00 cash deposit on 14 Feb?
3. Finance: what is transfer 7781 (line 111)?
4. Accountant: which bill does line 110 pay?
