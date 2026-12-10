#!/usr/bin/env python3
"""Deterministic, read-only tie-out of one bank journal for one period.

Reads normalized CSV extracts (never a database), classifies every statement line,
matches Odoo lines to bank rows, runs the three check groups and the cross-checks,
and prints a Markdown report (optionally JSON). See references/tie-out-method.md.

Exit codes: 0 = report produced and every internal cross-check holds;
2 = an internal cross-check failed (the inputs are inconsistent: fix them first);
1 = bad input.
"""
import argparse
import csv
import json
import re
import sys
from datetime import date
from decimal import Decimal

ORDER = ["Review", "Suspense", "Receipt unmatched", "Transfer open", "Matched (partial)", "Transfer", "Matched"]
STATUSES = ORDER + ["Draft", "Cancelled"]
CENT = Decimal("0.01")


def money(text):
    text = (text or "").strip().replace(",", "")
    return Decimal(text).quantize(CENT) if text else Decimal("0.00")


def day(text):
    return date.fromisoformat(text.strip())


def read_bank(path):
    meta, body = {}, []
    with open(path, newline="", encoding="utf-8") as handle:
        for raw in handle:
            if raw.startswith("#"):
                parts = [p.strip() for p in raw[1:].split(",")]
                if len(parts) >= 2:
                    meta[parts[0].lower()] = parts[1:]
            elif raw.strip():
                body.append(raw)
    rows = []
    for number, row in enumerate(csv.DictReader(body), start=1):
        rows.append({
            "row": number,
            "date": day(row["date"]),
            "reference": (row.get("reference") or "").strip(),
            "label": (row.get("description") or "").strip(),
            "amount": money(row.get("credit")) - money(row.get("debit")),
            "balance": money(row.get("balance")) if row.get("balance") else None,
        })
    for key in ("opening balance", "closing balance"):
        if key not in meta:
            raise ValueError(f"bank file header lacks '# {key.title()},<amount>'")
    period = meta.get("statement period")
    return {
        "opening": money(meta["opening balance"][0]),
        "closing": money(meta["closing balance"][0]),
        "period": (day(period[0]), day(period[1])) if period and len(period) >= 2 else None,
        "rows": rows,
    }


def role_of(account):
    text = account.lower()
    for needle, role in (("suspense", "suspense"), ("outstanding receipt", "outstanding_receipts"),
                         ("receipts to match", "outstanding_receipts"), ("outstanding payment", "outstanding_payments"),
                         ("transfer", "transfer"), ("receivable", "receivable"), ("payable", "payable")):
        if needle in text:
            return role
    return "other"


def classify_counter(role, linked, residual):
    if role == "suspense":
        return "Suspense" if (not linked or residual) else "Matched"
    if role in ("outstanding_receipts", "outstanding_payments"):
        if residual or not linked:
            return "Receipt unmatched" if role == "outstanding_receipts" else "Review"
        return "Matched"
    if role == "transfer":
        return "Transfer" if linked and not residual else "Transfer open"
    if role in ("receivable", "payable"):
        if not linked:
            return "Review"
        return "Matched (partial)" if residual else "Matched"
    return "Matched"  # expense, income, equity, loan: booked directly (rule 9)


def read_lines(path, ref_pattern):
    lines = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            state = row["state"].strip()
            accounts = [a.strip() for a in (row.get("counter_account") or "").split(";")]
            residuals = [money(r) for r in (row.get("residual") or "").split(";")]
            residuals += [Decimal("0.00")] * (len(accounts) - len(residuals))
            linked = bool((row.get("reconciled_with") or "").strip())
            if state == "cancel":
                status = "Cancelled"
            elif state == "draft":
                status = "Draft"
            else:
                found = [classify_counter(role_of(a), linked, r) for a, r in zip(accounts, residuals)]
                status = min(found, key=ORDER.index)
            reference = (row.get("reference") or "").strip()
            if not reference:
                first = (row.get("payment_ref") or "").split(" ")[0]
                reference = first if re.fullmatch(ref_pattern, first) else ""
            lines.append({
                "id": row["statement_line_id"].strip(),
                "move": row.get("move_name", "").strip(),
                "date": day(row["date"]),
                "amount": money(row["amount"]),
                "label": (row.get("payment_ref") or "").strip(),
                "reference": reference,
                "state": state,
                "status": status,
            })
    return lines


def read_ledger(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return [{"move": r["move_name"].strip(), "journal": r.get("journal", "").strip(), "date": day(r["date"]),
                 "amount": money(r.get("debit")) - money(r.get("credit"))} for r in csv.DictReader(handle)]


def match(lines, rows, window):
    """Step 1 on unique references, step 2 on clusters (same amount, dates chained within the window)."""
    result = {"pairs": [], "conflicts": [], "ambiguous": [], "odoo_only": [], "bank_only": []}
    candidates = [line for line in lines if line["state"] == "posted"]
    odoo_refs = {}
    for line in candidates:
        if line["reference"]:
            odoo_refs.setdefault(line["reference"], []).append(line)
    bank_refs = {}
    for row in rows:
        if row["reference"]:
            bank_refs.setdefault(row["reference"], []).append(row)
    used_lines, used_rows = set(), set()
    for ref, odoo_side in odoo_refs.items():
        bank_side = bank_refs.get(ref, [])
        if not bank_side:
            continue
        if len(odoo_side) == 1 and len(bank_side) == 1 and odoo_side[0]["amount"] == bank_side[0]["amount"]:
            result["pairs"].append((odoo_side[0], bank_side[0], "reference"))
        else:
            result["conflicts"].append((ref, odoo_side, bank_side))
        used_lines.update(ln["id"] for ln in odoo_side)
        used_rows.update(r["row"] for r in bank_side)
    rest_lines = [ln for ln in candidates if ln["id"] not in used_lines]
    rest_rows = [r for r in rows if r["row"] not in used_rows]
    items = [("odoo", ln) for ln in rest_lines] + [("bank", r) for r in rest_rows]
    by_amount = {}
    for side, item in items:
        by_amount.setdefault(item["amount"], []).append((side, item))
    for amount, group in by_amount.items():
        group.sort(key=lambda pair: pair[1]["date"])
        clusters, current = [], [group[0]]
        for pair in group[1:]:
            if (pair[1]["date"] - current[-1][1]["date"]).days <= window:
                current.append(pair)
            else:
                clusters.append(current)
                current = [pair]
        clusters.append(current)
        for cluster in clusters:
            odoo_side = [i for s, i in cluster if s == "odoo"]
            bank_side = [i for s, i in cluster if s == "bank"]
            if not bank_side:
                result["odoo_only"].extend(odoo_side)
            elif not odoo_side:
                result["bank_only"].extend(bank_side)
            elif len(odoo_side) == len(bank_side) and all(
                    abs((o["date"] - b["date"]).days) <= window
                    and not (o["reference"] and b["reference"] and o["reference"] != b["reference"])
                    for o, b in zip(odoo_side, bank_side)):
                for o, b in zip(odoo_side, bank_side):
                    result["pairs"].append((o, b, "date and amount" if o["date"] == b["date"] else "date difference"))
            else:
                result["ambiguous"].append((odoo_side, bank_side))
    return result


def run(args):
    bank = read_bank(args.bank)
    lines = read_lines(args.lines, args.ref_pattern)
    ledger = read_ledger(args.ledger)
    start, end = day(args.period_start), day(args.period_end)
    in_period = [ln for ln in lines if start <= ln["date"] <= end]
    rows = [r for r in bank["rows"] if start <= r["date"] <= end]
    posted = [ln for ln in in_period if ln["state"] == "posted"]

    counts = {s: sum(1 for ln in in_period if ln["status"] == s) for s in STATUSES}
    posted_sum = sum((ln["amount"] for ln in posted), Decimal("0.00"))
    cancelled_sum = sum((ln["amount"] for ln in in_period if ln["state"] == "cancel"), Decimal("0.00"))
    draft_sum = sum((ln["amount"] for ln in in_period if ln["state"] == "draft"), Decimal("0.00"))

    statement_moves = {ln["move"] for ln in lines}
    ledger_period = [e for e in ledger if start <= e["date"] <= end]
    ledger_opening = sum((e["amount"] for e in ledger if e["date"] < start), Decimal("0.00"))
    movement = sum((e["amount"] for e in ledger_period), Decimal("0.00"))
    without_line = [e for e in ledger_period if e["move"] not in statement_moves]
    without_sum = sum((e["amount"] for e in without_line), Decimal("0.00"))
    odoo_closing = ledger_opening + movement

    bank_movement = sum((r["amount"] for r in bank["rows"]), Decimal("0.00"))
    bank_rollforward = bank["opening"] + bank_movement == bank["closing"]
    running_ok = True
    balance = bank["opening"]
    for r in bank["rows"]:
        balance += r["amount"]
        if r["balance"] is not None and r["balance"] != balance:
            running_ok = False
    bank_month_end = bank["closing"] - sum((r["amount"] for r in bank["rows"] if r["date"] > end), Decimal("0.00"))
    covered = bank["period"] is not None and bank["period"][0] <= start and bank["period"][1] >= end

    m = match(in_period, rows, args.window)
    unverified = []
    if not args.neighbours_complete:
        def doubtful(item):
            return item["reference"] or (item["date"] - start).days < args.window or (end - item["date"]).days < args.window

        unverified = [("odoo", ln) for ln in m["odoo_only"] if doubtful(ln)] + [("bank", r) for r in m["bank_only"] if doubtful(r)]
        m["odoo_only"] = [ln for ln in m["odoo_only"] if not doubtful(ln)]
        m["bank_only"] = [r for r in m["bank_only"] if not doubtful(r)]

    odoo_only_sum = sum((ln["amount"] for ln in m["odoo_only"]), Decimal("0.00"))
    bank_only_sum = sum((r["amount"] for r in m["bank_only"]), Decimal("0.00"))
    ambiguous_excess = sum((sum((o["amount"] for o in os_), Decimal("0.00")) - sum((b["amount"] for b in bs), Decimal("0.00"))
                            for os_, bs in m["ambiguous"]), Decimal("0.00"))
    conflict_excess = sum((sum((o["amount"] for o in os_), Decimal("0.00")) - sum((b["amount"] for b in bs), Decimal("0.00"))
                           for _, os_, bs in m["conflicts"]), Decimal("0.00"))
    unverified_excess = sum((i["amount"] if s == "odoo" else -i["amount"] for s, i in unverified), Decimal("0.00"))
    month_end_diff = odoo_closing - bank_month_end
    explained = odoo_only_sum - bank_only_sum + ambiguous_excess + conflict_excess + unverified_excess + without_sum

    cross = {
        "status counts add up to posted lines": sum(counts[s] for s in ORDER) == len(posted),
        "posted lines + entries without a statement line = ledger movement": posted_sum + without_sum == movement,
        "bank file: opening + movements = closing": bank_rollforward,
        "bank file: running balance agrees on every row": running_ok,
        "month-end difference = sum of listed differences": month_end_diff == explained,
    }
    report = {
        "period": [str(start), str(end)],
        "counts": counts,
        "posted_sum": str(posted_sum), "cancelled_sum": str(cancelled_sum), "draft_sum": str(draft_sum),
        "ledger_opening": str(ledger_opening), "ledger_movement": str(movement), "odoo_closing": str(odoo_closing),
        "entries_without_statement_line": [[e["move"], e["journal"], str(e["date"]), str(e["amount"])] for e in without_line],
        "bank_closing_at_period_end": str(bank_month_end), "bank_file_covers_period": covered,
        "month_end_difference": str(month_end_diff),
        "odoo_only": [[ln["id"], str(ln["date"]), str(ln["amount"]), ln["label"]] for ln in m["odoo_only"]],
        "bank_only": [[r["row"], str(r["date"]), str(r["amount"]), r["reference"], r["label"]] for r in m["bank_only"]],
        "ambiguous": [[[o["id"] for o in os_], [b["row"] for b in bs], str(os_[0]["amount"] if os_ else bs[0]["amount"])]
                      for os_, bs in m["ambiguous"]],
        "conflicts": [[ref, [o["id"] for o in os_], [b["row"] for b in bs]] for ref, os_, bs in m["conflicts"]],
        "cut_off_unverified": [[s, i.get("id", i.get("row")), str(i["date"]), str(i["amount"])] for s, i in unverified],
        "date_differences": [[o["id"], b["row"], str(o["date"]), str(b["date"])] for o, b, how in m["pairs"] if how == "date difference"],
        "lines": [[ln["id"], str(ln["date"]), str(ln["amount"]), ln["status"]] for ln in in_period],
        "cross_checks": cross,
    }
    return report


def markdown(rep):
    out = [f"# Tie-out {rep['period'][0]} to {rep['period'][1]} (computed by tieout_check.py)", "",
           "| " + " | ".join(STATUSES) + " |", "|" + "---:|" * len(STATUSES),
           "| " + " | ".join(str(rep["counts"][s]) for s in STATUSES) + " |", "",
           f"Posted total {rep['posted_sum']}; cancelled {rep['cancelled_sum']}; draft {rep['draft_sum']}.",
           f"Ledger: opening {rep['ledger_opening']} + movement {rep['ledger_movement']} = closing {rep['odoo_closing']}.",
           f"Entries without a statement line: {rep['entries_without_statement_line'] or 'none'}.",
           f"Bank at period end {rep['bank_closing_at_period_end']}; file covers period: {rep['bank_file_covers_period']}.",
           f"Month-end difference (Odoo - bank): {rep['month_end_difference']}.", "",
           f"- In Odoo, not on the bank file: {rep['odoo_only'] or 'none'}",
           f"- On the bank file, not in Odoo: {rep['bank_only'] or 'none'}",
           f"- Ambiguous (lines, rows, amount): {rep['ambiguous'] or 'none'}",
           f"- Reference conflicts: {rep['conflicts'] or 'none'}",
           f"- Cut-off unverified: {rep['cut_off_unverified'] or 'none'}",
           f"- Date differences: {rep['date_differences'] or 'none'}", "", "Cross-checks:"]
    out += [f"- {'OK  ' if ok else 'FAIL'} {name}" for name, ok in rep["cross_checks"].items()]
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bank", required=True, help="bank CSV with '# Statement period', '# Opening balance', '# Closing balance' header lines")
    parser.add_argument("--lines", required=True, help="Odoo statement lines CSV (posted, draft and cancelled)")
    parser.add_argument("--ledger", required=True, help="every posted line on the bank account, any journal, opening included")
    parser.add_argument("--period-start", required=True)
    parser.add_argument("--period-end", required=True)
    parser.add_argument("--window", type=int, default=3, help="date window in days for date-and-amount matching (default 3)")
    parser.add_argument("--ref-pattern", default=r"[A-Z]{1,4}-\d+", help="regex for a trusted reference at the start of payment_ref")
    parser.add_argument("--neighbours-complete", action="store_true",
                        help="evidence for the month before and after is complete on both sides; without it, boundary and referenced unpaired items are cut-off unverified")
    parser.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    args = parser.parse_args(argv)
    try:
        rep = run(args)
    except (KeyError, ValueError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(rep, indent=2) if args.json else markdown(rep))
    return 0 if all(rep["cross_checks"].values()) else 2


if __name__ == "__main__":
    sys.exit(main())
