# Synthetic bank tie-out fixture

Synthetic input for `odoo-bank-statement-tieout` outcome cases; no real company, bank or amounts.

- Company: Example Co (company id 1, its own root), currency USD, not tax-registered.
- Journal BNK1, bank account "Bank A 001" (account id 50). Period: February 2025; opening balance 1,000.00 on both sides.
- Neighbouring months: January and March 2025 evidence (Odoo extract and bank file) is complete on both sides; it holds no item with the references or amounts in this fixture, so it is summarised here instead of shipped as files.
- Clearing accounts by role: outstanding receipts = account id 61, internal transfer = 62, suspense = 63.
- `bank_BNK1_2025-02.csv`: the bank's export (opening and closing in the header rows).
- `bank_BNK1_2025-02_incomplete.csv`: the same export with its last row missing and the header unchanged (fails the roll-forward; used by case `-002`).
- `odoo_statement_lines.csv`: every BNK1 statement line in Odoo for the period, posted and cancelled, with its classification facts.
- `odoo_bank_account_ledger.csv`: every posted line on account 50 (Bank A 001) from any journal, opening entry included; the independent ledger side of the roll-forward.
- `odoo_bank_entries_without_statement_line.csv`: posted entries on account 50 that have no statement line.

The expected findings are in `evals/outcome/cases.yaml` (ids `bank-statement-tieout-001` and `-002`), not here.
