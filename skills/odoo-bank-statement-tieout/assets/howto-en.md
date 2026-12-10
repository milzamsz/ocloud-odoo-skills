# How to use (English)

Copy into the workbook's "How to use (EN)" sheet, one paragraph per row. Replace <...> with the project's journals and accounts.

Purpose: every bank statement line of <journals> from <period start> to <period end> is mapped to the transaction behind it in Odoo.
Lines after <period end> are information only (Period = "<month> (info)"): the month is still open and its statements are not complete.

One sheet per bank. Status column:
  Matched = reconciled with an invoice, bill, payment or entry. Column Document(s) shows it.
  Matched (partial) = linked, but an amount is still due (column Residual). Usually a wrong amount, a bank fee or FX. Check it.
  Transfer = money moved between our own accounts (<internal transfer account>); both legs are paired.
  Transfer open = <internal transfer account>, no pair yet. Document(s) holds a proposed pair (same amount, other account, within <N> days). A proposal only; nothing is linked.
  Receipt unmatched = customer receipt on <outstanding receipts account> not yet matched to an invoice. An open invoice of the same amount is shown as a candidate; otherwise "waits for accountant".
  Suspense = <suspense account>, not classified. Column Account holds the suggested account, Confidence how sure it is. If a draft exists, its number shows in Document(s) with the prefix DRAFT.
  Cancelled = entry cancelled in Odoo; no effect on the ledger.
  Review = fits none of the above; look at it in Odoo.

Column "On statement file": Yes = the line is in the bank's file; No = the line is in Odoo but not in the bank's file (for example a payment typed by hand as a bank line). Check the "No" lines first. Ambiguous = same date and amount appear a different number of times in Odoo and the bank's file. Not covered = the bank's file does not cover that date; ask for the file before judging the line.

Links: Prod URL opens the entry on production; Local URL opens the local copy (same id, because the copy is a restore of the production dump).

What Finance fills in: the DECISION column on every line that needs action.
  Confirm = the proposal is right. Change = partly right: write the change in Note (partner, account). Reject = wrong, the proposal is dropped.
  Proposals for suspense lines: invoice for a confirmed sale, vendor bill for a confirmed purchase; transfers, refunds and loans get their own proposal. Partner "<placeholder partner>" means the partner is unknown: name the right one before you Confirm.
  <Tax line: "No proposed document carries tax; the company is not tax-registered." or the confirmed tax rule.>

Flow: Finance fills DECISION -> the accountant approves -> the owner authorizes production -> a separate, approved correction procedure carries out the confirmed proposals. This map changes nothing in Odoo.
The map only reads data. Run it again after changes in Odoo; statuses and links are refreshed.

Checks: the Summary sheet shows three groups. "Map = Odoo" must be all OK. "Roll-forward" lists bank entries without a statement line. "Odoo = bank files" lists every GAP in both directions (in Odoo but not in the bank file, in the bank file but not in Odoo); a GAP is a finding to resolve, not an error in this workbook.
