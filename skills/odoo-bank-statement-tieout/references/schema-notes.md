# Schema notes

Load before writing any SQL or ORM read. Verified on Odoo 20.0 Community only; for 17, 18 and 19 confirm each column against the target source before use.

## Tables used (Odoo 20.0 CE)

| Table | Columns used | Note |
|---|---|---|
| `account_bank_statement_line` | `id`, `move_id`, `amount`, `payment_ref`, `is_reconciled` | journal and date come from the move |
| `account_move` | `id`, `name`, `ref`, `date`, `state`, `journal_id`, `move_type` | `state = 'cancel'` for cancelled entries |
| `account_move_line` | `move_id`, `account_id`, `balance`, `debit`, `credit`, `reconciled`, `parent_state`, `partner_id`, `name` | `parent_state = 'posted'` for ledger sums |
| `account_partial_reconcile` | `debit_move_id`, `credit_move_id`, `amount` | follow both sides |
| `account_journal` | `id`, `code`, `default_account_id`, `suspense_account_id` | liquidity line = line on `default_account_id` |
| `account_account` | `id`, `code_store`, `account_type` | see account codes below |

## Account codes

Since 18.0 the account code is company-dependent and stored as JSON in `account_account.code_store`, keyed by company id:

    WHERE a.code_store->>'1' = '1090'          -- company id 1

On 17.0 and earlier, the code is the plain column `account_account.code`. In ORM reads, `account.account.code` works on every version.

## Liquidity line vs counter-line

    counter-lines = lines of the statement line's move whose account_id <> journal.default_account_id

## Ledger balance at month end

    SELECT date_trunc('month', l.date), sum(l.balance)
    FROM account_move_line l JOIN account_journal j ON j.default_account_id = l.account_id
    WHERE j.code = :journal AND l.parent_state = 'posted'
    GROUP BY 1 ORDER BY 1;          -- cumulate in code

## Links

Odoo 17 and later: `<base>/odoo/account.move/<move id>` opens the entry (the statement line opens through its move). On a local restore of a production dump the ids are equal, so the local link is the same path on the local base URL.

## Local core older than the production schema

A production dump can carry columns that the local Odoo core does not know, and the shell then fails to load the registry. On the copy only: add the missing columns with `ALTER TABLE ... ADD COLUMN`, or read with plain SQL (psycopg2) and skip the ORM. Never run a module upgrade to "fix" this on the only copy.
