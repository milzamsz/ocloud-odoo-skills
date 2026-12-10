import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "odoo-bank-statement-tieout" / "scripts" / "tieout_check.py"
FIXTURE = ROOT / "evals" / "fixtures" / "bank-tieout-synthetic"


def run(bank, *extra):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--bank", str(FIXTURE / bank),
         "--lines", str(FIXTURE / "odoo_statement_lines.csv"),
         "--ledger", str(FIXTURE / "odoo_bank_account_ledger.csv"),
         "--period-start", "2025-02-01", "--period-end", "2025-02-28", "--json", *extra],
        capture_output=True, text=True, check=False,
    )
    return result.returncode, json.loads(result.stdout)


def test_fixture_matches_example_report():
    code, rep = run("bank_BNK1_2025-02.csv", "--neighbours-complete")
    assert code == 0
    counts = {k: v for k, v in rep["counts"].items() if v}
    assert counts == {"Matched": 6, "Receipt unmatched": 2, "Suspense": 1, "Review": 1, "Cancelled": 1}
    assert (rep["posted_sum"], rep["cancelled_sum"]) == ("8650.00", "2000.00")
    assert (rep["ledger_movement"], rep["odoo_closing"], rep["bank_closing_at_period_end"]) == ("4150.00", "5150.00", "4820.00")
    assert rep["month_end_difference"] == "330.00"
    assert [ln[0] for ln in rep["odoo_only"]] == ["104", "105", "106"]
    assert [r[3] for r in rep["bank_only"]] == ["R-2009"]
    assert rep["ambiguous"] == [[["108", "109"], [6], "250.00"]]
    assert rep["entries_without_statement_line"][0][0] == "MISC/2025/02/0007"
    assert all(rep["cross_checks"].values())


def test_incomplete_bank_file_fails_its_roll_forward():
    code, rep = run("bank_BNK1_2025-02_incomplete.csv", "--neighbours-complete")
    assert code == 2
    assert rep["cross_checks"]["bank file: opening + movements = closing"] is False


def test_referenced_bank_row_is_cut_off_unverified_without_neighbour_evidence():
    code, rep = run("bank_BNK1_2025-02.csv")
    assert ["bank", 7, "2025-02-25", "-80.00"] in rep["cut_off_unverified"]
    assert rep["bank_only"] == []
    assert code == 0
