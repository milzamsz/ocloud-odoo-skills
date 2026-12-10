# Example tie-out report (synthetic)

Synthetic data for illustration and the outcome evaluation; no real company. Shape of the short report the skill requires.

Database: `example_restore_20260101` (restore of the production dump of 1 Jan 2026). Period: Jan–Mar 2025, April as information.

## Lines by status (Jan–Mar)

| Journal | Lines | Matched | Partial | Transfer | Transfer open | Receipt unmatched | Suspense | Cancelled | Review |
|---|---|---|---|---|---|---|---|---|---|
| BNK1 Bank A 001 | 62 | 48 | 1 | 4 | 1 | 3 | 4 | 1 | 0 |
| BNK2 Bank A 002 | 51 | 40 | 0 | 4 | 1 | 0 | 6 | 0 | 0 |
| WAL1 Wallet | 37 | 33 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |

## Check layer 1: map = Odoo

18 checks (3 journals × 3 months × count and sum): 18 OK, 0 DIFF.

## Check layer 2: Odoo = bank files

| Journal | Month | Finding | Lines | Amount | Data needed |
|---|---|---|---|---|---|
| BNK1 | Feb | Lines in Odoo not on the bank file; label pattern "<code> - INV/..."; offset by a manual entry "receipts entered by hand" | 3 | +4,500.00 | none: Finance to confirm removal |
| BNK1 | Feb | Month-end balance ties only because of the offset entry above | – | 0.00 | – |
| BNK2 | Mar | Odoo month-end exceeds the bank by 1,200.00; two lines carry real bank references the March file lacks | 2 | +1,200.00 | the missing March rows from the bank |

## Proposed fixes (waiting for approval, nothing applied)

1. Remove the 3 hand-typed BNK1 lines (unreconcile, draft, cancel) and cut the February offset entry by 4,500.00. Dry-run self-check: month-end balances unchanged; clearing account −4,500.00. Waits for: Finance's confirmation, owner's go, backup.
2. Drafts for the 14 suspense lines (`ref = STL-<id>`, placeholder partner for 9, no tax). Waits for: DECISION column, accountant approval.

## Open questions

1. Finance: are the 3 BNK1 February lines receipts that reached another account?
2. Bank: please send the March rows for account 002 with references R-1001 and R-1002.
