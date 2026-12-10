# Tie-out method

Load before normalizing bank evidence (workflow step 3) and before the checks (step 5).

## Evidence: one normalized table per journal

| Column | Meaning |
|---|---|
| date | booking date as the bank prints it (not value date, unless the journal uses value date) |
| label | the bank's description lines joined, whitespace and line breaks collapsed |
| reference | bank reference or wallet transaction id, when the file has one |
| amount | signed, in the journal's currency: + money in, − money out |
| balance | the bank's running balance on that row, when the file has one |
| source | file name + row number, so every row can be traced back |

Typical source shapes:

- **Bank export with header and footer rows** (opening, ledger and available balance at the top, "printed by/on" at the bottom; separate debit and credit columns). Strip header and footer rows; amount = credit − debit. When two files cover one account, the first file's closing balance must equal the second file's opening balance before they are joined.
- **Wallet or card platform export with transaction ids** (often newest first, with a status column). Keep only completed rows, sort by timestamp ascending, use the platform balance column for the check, keep the transaction id as `reference`.

## Roll-forward check per file (before anything else)

    opening balance + sum(amounts) = closing balance

and, where the file has a running balance, the recomputed balance equals the bank's on every row. Compare in the journal's currency, rounded to its precision. A file that fails is incomplete evidence: report it and ask for a complete file; do not use it to judge Odoo.

The roll-forward proves the file is consistent, not that it is complete. Also check coverage: the file must state its statement period (from-to dates in its header), or Finance must confirm the period in writing and the report says so. First and last row dates do not prove coverage. The stated period must cover the period being tied out, and consecutive files must join without a gap in dates or balance. Odoo lines dated outside the covered period get "Not covered", not "No".

## Month-end anchor

After the roll-forward passes, walk back from the closing balance:

    bank balance at month end M = closing balance − sum(amounts of rows dated after M)

Compare it with the Odoo ledger balance of the journal's bank account at month end (posted lines, cumulative, in the journal currency). Match the scopes first: the bank side and the ledger side must cover the same thing. When several journals that stand for different bank accounts post to one ledger account, compare the ledger balance with the sum of those bank accounts' anchored balances; a per-journal comparison is **unverified** unless every entry, including those from miscellaneous journals, is proven to belong to one bank account. For a foreign-currency journal, first check `currency_id` on every posted line of the bank account, whatever journal posted it, through the ORM or SQL alike: when all carry the journal currency, sum `amount_currency`; when any does not, report the month-end balance as **unverified** and list those lines until a valid basis is agreed. Do not use running balances from a compiled workbook or from statement records in Odoo; both drift when lines were edited, deleted or imported twice.

## Check groups

Report them under separate headings with separate counts. Never sum them into one "OK".

### 1. Map = Odoo (internal)

The map must hold exactly the statement-line population Odoo holds for the journal and period: same ids, same counts and totals per month, with posted, draft and cancelled lines counted in separate columns. Expected: zero differences. A difference means the map's query dropped or double-counted lines; fix the map before reporting anything else.

### 2. Bank account roll-forward (internal)

    ledger movement of the bank account = posted statement lines + posted bank-account entries without a statement line

List the second group (manual offsets, opening entries, misposted entries). It explains how a month can tie at the balance while its lines are wrong. Each entry in the period needs an explanation with evidence (opening balance, approved correction, a bank row it stands for). A bank row can support only one posting on the bank account: if it is already matched to a statement line, it cannot also explain an entry without a statement line; report the pair as a possible **double booking**. While any is unexplained, the month's Odoo = bank files result is not OK, even when the entries net to zero.

### 3. Odoo = bank files (external)

Match each statement line to an evidence row, each row used once:

1. on the stable reference (bank reference, wallet transaction id) when both sides carry one, and only when the reference is unique on each side and amount and currency also agree. A reference that repeats, or that matches with a different amount or currency, is a **conflict**: report it (possible duplicate import or edited amount) and never fall back to date and amount for it. Two trusted references that differ can never pair with each other, even on the same date and amount; each of them may still pair with a line or row without a reference in step 2;
2. everything not paired in step 1 and not in a conflict, across the whole evidence window (month before, period, month after), in **clusters**: lines and rows with the same signed amount and currency whose dates chain within a stated window (3 days is a sensible default; state it). Two items whose trusted references differ never pair. Per cluster, decide before locking any pair:
   - items on one side only: each is a **gap** on that side;
   - the same count on both sides and the pairing in date order uses only allowed pairs, each within the window: all match; pairs with different dates are **date differences** (a **cut-off difference** when they cross a month end). If another complete pairing within the window would put any item in a different month, the cluster cannot prove the cut-off: mark it **ambiguous** (cut-off) instead. When a cluster holds more than one item per side, also compare labels: Odoo lines that repeat the same label while the bank rows differ (or the reverse) are a **possible duplicate** masking a missing item, and the cluster is ambiguous until a distinguishing document (deposit slip, original transaction id) decides it;
   - anything else: the whole cluster is **ambiguous**, unless an item cannot pair in any one-to-one pairing, which is a gap. Never pick a pairing to make the cluster match.

  Every pair made in step 2 rests on date and amount only, so check its labels too: when the labels point to different counterparties, branches or transactions, or the Odoo label repeats a transaction already paired in step 1, the pair is **ambiguous (label mismatch)** until a distinguishing document decides it. Missing or generic labels are not a mismatch.

  Matching on the same date first and then looking for date differences is wrong: an early same-date pair can leave two false gaps.

A pair matched across months (Odoo date in one month, bank date in another) stays matched for traceability but is reported as a **cut-off difference** with both dates; the months involved are not OK until it is explained.

Cancelled lines are excluded from matching; otherwise a cancelled duplicate takes the real line's evidence. Draft lines (entry not posted) are matched for information only: a bank row that pairs only with a draft line is reported as **not posted**, the draft lines are counted and summed apart, and the month is not OK until they are posted or explained. Only posted lines prove that a bank row is booked.

Report, per journal and month:

- Odoo lines not on the bank file (with ids and sum);
- bank rows not in Odoo (with source rows and sum);
- ambiguous matches and reference conflicts;
- Odoo month-end balance vs the anchored bank balance.

A month can tie at the balance while gaps in both directions cancel each other out; the two-way list is what proves it does not.

Typical causes of Odoo lines not on the file, in the order to check them:

1. lines typed by hand as bank lines for receipts that never hit this account, offset by a monthly manual entry (visible in check group 2);
2. a file imported twice, or an old migration import plus a new one;
3. lines dated in the wrong month;
4. the bank file itself is incomplete: ask for the missing rows; never edit Odoo to match an incomplete file.

## Period boundary

Map the locked period in full; show the following month as information only, because its statements are usually incomplete. Checks for the information month are reported but do not block. Match against the month before and the month after as well: a line booked on one side of the period boundary and the bank row on the other is a cut-off difference, not a gap. When the neighbouring month's evidence is missing on either side (Odoo extract or bank file), every Odoo line and every bank row within the date window of the boundary is "cut-off unverified" and stays off both gap lists: unpaired ones are not gaps, and paired ones (on reference-less date and amount) are not proven either, because the missing month could hold a competing candidate. The month's cut-off is not OK until that evidence arrives. Reference matching has no date window, so an unpaired item that carries a trusted reference may be booked on the other side in the neighbouring month at any date: while the other side's evidence for the month before and the month after is missing, such items are "cut-off unverified" as well, wherever they fall in the period.
