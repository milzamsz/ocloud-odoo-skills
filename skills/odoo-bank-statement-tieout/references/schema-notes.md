# Schema notes

Load before writing any SQL or ORM read. Checked against Odoo 20.0 Community source; differences on 17 to 19 are named where known. Confirm every column against the target version's source before use.

## Prefer the ORM

With a matching restore, read through the ORM in the approved company context (`env['account.bank.statement.line'].with_company(company)`); it applies the version's own rules for account codes, liquidity lines and currencies. Use plain SQL only when the ORM cannot load (schema mismatch) or is too slow, and then:

- pass every value as a query parameter;
- filter by verified company id, journal ids and account ids, not by codes alone (codes repeat across companies, and two journals can share a liquidity account);
- bound every query by date;
- state the currency basis: `balance` is company currency, `amount_currency` is the line currency.

## Tables used (Odoo 20.0 CE)

| Table | Columns used | Note |
|---|---|---|
| `account_bank_statement_line` | `id`, `move_id`, `amount`, `payment_ref`, `is_reconciled`, `company_id` | journal and date come from the move |
| `account_move` | `id`, `name`, `ref`, `date`, `state`, `journal_id`, `move_type`, `company_id` | `state = 'cancel'` for cancelled entries |
| `account_move_line` | `move_id`, `account_id`, `balance`, `amount_currency`, `currency_id`, `amount_residual`, `amount_residual_currency`, `reconciled`, `parent_state`, `partner_id`, `name` | `parent_state = 'posted'` for ledger sums |
| `account_partial_reconcile` | `debit_move_id`, `credit_move_id`, `amount`, `debit_amount_currency`, `credit_amount_currency` | follow both sides; check company and line-currency residuals on each side, rounded to each currency |
| `account_journal` | `id`, `code`, `company_id`, `default_account_id`, `suspense_account_id`, `currency_id` | |
| `account_account` | `id`, `account_type` and the code (below) | |

## Account codes

- 17.0: plain column `account_account.code`.
- 18.0 to 20.0: company-dependent, stored as JSON in `account_account.code_store` and keyed by the **root** company id (`company.root_id`), not by a branch id. In SQL: `a.code_store->>'<root company id>'`. Prefer resolving codes to account ids once through the ORM, then filter SQL by id.

## Liquidity line vs counter-line

Do not assume "every line not on `default_account_id` is a counter-line". Odoo splits a statement entry into liquidity, suspense and other lines with its own method (in 20.0 it also treats accounts of the liquidity types, such as bank and cash or credit card, as liquidity). Use that split through the ORM on the target version, or reproduce it from the target source, and mark entries where the split is ambiguous as Review.

## Ledger balance at month end

    SELECT date_trunc('month', l.date) AS month, sum(l.balance), sum(l.amount_currency)
    FROM account_move_line l
    WHERE l.account_id = %(bank_account_id)s AND l.company_id = %(company_id)s
      AND l.parent_state = 'posted' AND l.date <= %(period_end)s
    GROUP BY 1 ORDER BY 1;          -- cumulate in code; use amount_currency only after checking every line has the journal's currency_id

Take the balance from the whole bank account for the verified company, not from the statement journal alone: entries on the bank account posted from other journals (manual offsets in a miscellaneous journal) belong to the roll-forward. Show the source journal per entry. When several statement journals share one bank account, report the split by `move.journal_id` and mark attributions that are not proven.

## Links

- 17.0: `<base>/web#id=<move id>&model=account.move&view_type=form`.
- 18.0 and later: `<base>/odoo/account.move/<move id>`.

The statement line opens through its move. On a local restore of a production dump the ids are equal, so the local link is the same path on the local base URL.

## Schema mismatch

A production dump restored under an older or different core and addon set may not load in the ORM. Restore on a matching core and addons. If that is impossible, read with plain SQL from the schema as it is. Do not add columns or run upgrades to make the ORM load: that changes the copy, and its results would no longer describe production.
