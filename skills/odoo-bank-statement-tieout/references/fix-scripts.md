# Fix scripts

Load only when the user asks for fixes (workflow step 7). Nothing here runs without that request.

## Contract for every fix script

- Dry run by default; changes are kept only with `APPLY=1` in the environment. A dry run ends with a rollback and says so.
- Idempotent: a second run finds nothing left to do.
- Self-check before commit, computed in the same transaction: if it fails, roll back and print the differences.
- Prints one line per changed record (id, date, amount, what changed) and a total.
- Rehearsal order: local restore → production dry run → owner's explicit go → named backup → production apply → map re-run on a fresh dump.
- Never posts. Never unlinks a posted entry.

## Pattern A: drafts for suspense lines

For each unreconciled suspense line in the period:

- money in → customer invoice draft; money out → vendor bill draft;
- one line, amount = the bank amount, invoice date = due date = bank date;
- account: the rule's suggestion when it fits the direction, else a named fallback account to be set when confirming;
- partner: an existing partner only when exactly one partner matches the payer's name; otherwise one shared placeholder partner such as "Unknown vendor - to confirm";
- `ref = STL-<statement line id>` plus the wallet transaction code when there is one; skip lines that already have a non-cancelled move with that ref;
- no tax unless the company is tax-registered and the user confirmed the tax;
- write a CSV of what was created (statement line id, kind, partner, account, ref, move id, note).

The later apply step (posting and reconciling against the statement line) refuses drafts whose partner is still the placeholder or whose DECISION is not Confirm, and needs its own approval.

## Pattern B: removing lines the bank file does not contain

Use only for lines the user has named (by statement line id) after reviewing them. Typical case: receipts typed by hand as bank lines, with a monthly manual offset entry that keeps the balance tied.

Per line:

1. assert the entry is posted, reconciled, and its counter-line is the expected account type;
2. remove its reconciliation (the invoice becomes open again);
3. reset the entry to draft, then cancel it (keep the record for audit).

Per month, the offset entry is cut by the removed amount in one write that changes all its lines together (so it stays balanced), then reposted; cancelled when nothing is left.

Self-check: every month-end balance of the bank journals is unchanged, and the clearing account moves by exactly the removed total. Any difference rolls everything back.

## Pattern C: clean re-import of a period

When a journal holds far more lines than the bank export (hundreds of extra lines across months), line-by-line removal is the wrong tool. Plan instead:

1. normalized bank files for the period, each with a passing balance check;
2. the list of reconciliations to restore after the re-import;
3. removal of the period's statement lines on a rehearsal copy, re-import, re-match, map re-run;
4. production only after a full rehearsal and the owner's go.

This is its own plan with its own approval; do not start it from a tie-out request.
