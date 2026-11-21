#!/usr/bin/env python3
"""Build the FIFO Swing Pay-Split & Budget Planner workbook."""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from styles import add_name
from sheet_lists_start import write_lists, write_quick_start
from sheet_roster_pay import write_roster, write_pay
from sheet_split_goals_exp import write_split, write_goals, write_expenses
from sheet_budget import write_budget


def _named_ranges(wb, split_total_row, exp_helpers, tot_m):
    h_every, h_second, h_annual = exp_helpers
    add_name(wb, "RosterType", "'Roster Setup'!$C$7")
    add_name(wb, "DaysOn", "'Roster Setup'!$C$8")
    add_name(wb, "DaysOff", "'Roster Setup'!$C$9")
    add_name(wb, "StartDate", "'Roster Setup'!$C$12")
    add_name(wb, "PayLag", "'Roster Setup'!$C$13")
    add_name(wb, "BudgetStart", "'Roster Setup'!$H$6")
    add_name(wb, "BudgetEnd", "'Roster Setup'!$H$7")
    add_name(wb, "CycleLength", "'Roster Setup'!$H$8")
    add_name(wb, "PayCountWindow", "'Roster Setup'!$H$10")
    add_name(wb, "PayMethod", "'Pay per swing'!$C$6")
    add_name(wb, "PlanningPay", "'Pay per swing'!$C$33")
    add_name(wb, "SplitTotal", f"'Pay-Split'!$F${split_total_row}")
    add_name(wb, "SplitStatus", "'Pay-Split'!$D$6")
    add_name(wb, "StartingBuffer", "'Monthly Budget'!$D$8")
    add_name(wb, "EverySwingCost", f"'Swing Expenses'!$F${h_every}")
    add_name(wb, "EverySecondCost", f"'Swing Expenses'!$F${h_second}")
    add_name(wb, "AnnualExpenseYear", f"'Swing Expenses'!$F${h_annual}")
    add_name(wb, "IncomeYear", f"'Monthly Budget'!$D${tot_m}")
    add_name(wb, "HomeBillsYear", f"'Monthly Budget'!$E${tot_m}")
    add_name(wb, "SwingCostsYear", f"'Monthly Budget'!$F${tot_m}")
    add_name(wb, "YearSurplus", f"'Monthly Budget'!$H${tot_m}")
    add_name(wb, "TightestMonth", "'Monthly Budget'!$N$8")


def build_workbook(path: Path) -> Path:
    wb = Workbook()
    default = wb.active
    wb.remove(default)

    write_lists(wb)
    write_quick_start(wb)
    write_roster(wb)
    write_pay(wb)
    _split_ws, split_total_row, _leftover = write_split(wb)
    _bud, first_b, last_b, tot_b, first_m, last_m, tot_m = write_budget(wb)
    write_goals(wb)
    _exp, exp_first, exp_last, tot_exp, h_every, h_second, h_annual = write_expenses(wb)
    _named_ranges(wb, split_total_row, (h_every, h_second, h_annual), tot_m)

    order = [
        "Quick Start",
        "Roster Setup",
        "Pay per swing",
        "Pay-Split",
        "Monthly Budget",
        "Savings Goals",
        "Swing Expenses",
        "Lists",
    ]
    for i, name in enumerate(order):
        wb.move_sheet(name, offset=i - wb.sheetnames.index(name))

    wb.properties.creator = "Digital Product Factory"
    wb.properties.title = "FIFO Swing Pay-Split & Budget Planner"
    wb.properties.subject = "Excel and Google Sheets planner for Aussie FIFO workers and families"
    wb.properties.description = (
        "Roster, pay-split, monthly budget, savings goals and swing expenses. "
        "General info only — not financial, tax or legal advice."
    )
    wb.properties.keywords = "FIFO, budget, pay split, roster, Australia"
    wb.properties.created = datetime(2026, 11, 10, 12, 0, 0)
    wb.properties.modified = datetime.now()
    wb.active = wb["Quick Start"]

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "deliverables" / "Aussie-FIFO-Swing-Budget-Planner.xlsx"
    p = build_workbook(out)
    print("Wrote", p, p.stat().st_size)
