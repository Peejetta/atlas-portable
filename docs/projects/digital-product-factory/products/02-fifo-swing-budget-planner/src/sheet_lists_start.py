"""Lists and Quick Start tabs."""
from openpyxl.styles import Font, Alignment, Protection, Border
from styles import *
from constants import *


def write_lists(wb):
    ws = wb.create_sheet("Lists")
    ws.sheet_properties.tabColor = "777777"
    set_col_widths(ws, [3, 48, 12, 12, 48, 3, 42, 18])
    apply_header_bar(ws, 1, 2, 5, "Dropdown lists — add a row if you need a new roster type")
    ws["B2"] = "You can add roster types below (type, days on, days off). The other lists feed the dropdowns — leave the wording as-is unless you're sure."
    ws["B2"].font = font_small
    ws.merge_cells("B2:E2")

    headers = ["Roster type (dropdown)", "Days on", "Days off", "Notes"]
    for i, h in enumerate(headers, 2):
        ws.cell(3, i, h)
    style_header_row(ws, 3, 2, 5)

    rosters = [
        ("2 weeks on / 1 week off (2/1)", 14, 7, "Common on a lot of mine and gas sites"),
        ("8 days on / 6 days off (8/6)", 8, 6, "14-day cycle, close to even time"),
        ("1 week on / 1 week off (7/7)", 7, 7, "Even time, week on / week off"),
        ("14 days on / 14 days off (14/14)", 14, 14, "Even time, 28-day cycle"),
        ("Custom", "", "", "Type your own days on and days off on the Roster Setup tab"),
    ]
    for i, (n, on, off, notes) in enumerate(rosters, 4):
        ws.cell(i, 2, n).font = font_body
        ws.cell(i, 2).protection = locked
        ws.cell(i, 2).border = border
        if n == "Custom":
            style_input(ws.cell(i, 3), example=False, fmt=INT)
            style_input(ws.cell(i, 4), example=False, fmt=INT)
            ws.cell(i, 3).value = None
            ws.cell(i, 4).value = None
        else:
            ws.cell(i, 3, on)
            style_formula(ws.cell(i, 3), fmt=INT, align=center)
            ws.cell(i, 3).protection = unlock
            ws.cell(i, 4, off)
            style_formula(ws.cell(i, 4), fmt=INT, align=center)
            ws.cell(i, 4).protection = unlock
        ws.cell(i, 3).alignment = center
        ws.cell(i, 4).alignment = center
        ws.cell(i, 5, notes).font = font_small
        ws.cell(i, 5).protection = locked

    for i in range(9, 14):
        for c in range(2, 5):
            style_input(ws.cell(i, c))
        ws.cell(i, 3).number_format = INT
        ws.cell(i, 4).number_format = INT
        ws.cell(i, 3).alignment = center
        ws.cell(i, 4).alignment = center

    ws["G3"] = "Pay method"
    ws["G3"].font = font_header
    ws["G3"].fill = fill_navy
    methods = [
        "Enter my take-home (net) per swing",
        "Enter my gross per swing",
        "Estimate from hourly rate (rough guide only)",
    ]
    for i, m in enumerate(methods, 4):
        ws.cell(i, 7, m).font = font_small_dark
        ws.cell(i, 7).protection = locked

    ws["G8"] = "Split type"
    ws["G8"].font = font_header
    ws["G8"].fill = fill_navy
    ws["G9"] = "%"
    ws["G10"] = "$"

    ws["G12"] = "Yes/No"
    ws["G12"].font = font_header
    ws["G12"].fill = fill_navy
    ws["G13"] = "Yes"
    ws["G14"] = "No"

    ws["G16"] = "Bill frequency"
    ws["G16"].font = font_header
    ws["G16"].fill = fill_navy
    freqs = ["Weekly", "Fortnightly", "Monthly", "Quarterly", "Twice a year", "Annual", "One-off"]
    for i, f in enumerate(freqs, 17):
        ws.cell(i, 7, f).font = font_small_dark
        ws.cell(i, 7).protection = locked

    ws["G25"] = "Expense frequency"
    ws["G25"].font = font_header
    ws["G25"].fill = fill_navy
    efreq = ["Every swing", "Every 2nd swing", "Annual", "One-off"]
    for i, f in enumerate(efreq, 26):
        ws.cell(i, 7, f).font = font_small_dark
        ws.cell(i, 7).protection = locked

    ws["G31"] = "Due month (1 = Jan)"
    ws["G31"].font = font_header
    ws["G31"].fill = fill_navy
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for i, m in enumerate(months, 32):
        ws.cell(i, 7, i - 31).font = font_small_dark
        ws.cell(i, 8, m).font = font_small
        ws.cell(i, 7).alignment = center

    ws["B16"] = "This tab is just the dropdown source. It isn't part of the planner you need to fill in."
    ws["B16"].font = font_muted
    ws.merge_cells("B16:E16")
    footer_row(ws, 18, 2, 5)
    thin_page(ws, "FIFO Swing Planner — Lists", area="$B$1:$H$44")
    protect_sheet(ws)
    return ws


def write_quick_start(wb):
    ws = wb.create_sheet("Quick Start", 0)
    ws.sheet_properties.tabColor = ORANGE
    set_col_widths(ws, [2.2, 5, 88])
    apply_header_bar(ws, 1, 2, 3, "FIFO Swing Pay-Split & Budget Planner", height=30)
    ws.merge_cells("B2:C2")
    ws["B2"] = "For Aussie FIFO workers and the family at home. Split each swing's pay, and see which months run short. Works in Excel and Google Sheets. No macros."
    ws["B2"].font = Font(name="Arial", size=10, color=MUTED)
    ws["B2"].alignment = left
    ws.row_dimensions[2].height = 28

    ws.merge_cells("B3:C3")
    ws["B3"] = "The orange cells are EXAMPLE DATA — type over them with your own numbers. Nothing in the example is a recommendation."
    ws["B3"].font = font_banner
    ws["B3"].fill = fill_example
    for col in (2, 3):
        ws.cell(3, col).fill = fill_example
    ws.row_dimensions[3].height = 22

    section_bar(ws, 5, 2, 3, "SET UP ONCE (about 10 minutes)")
    steps_setup = [
        ("1", "Roster Setup tab: type your name, pick your roster (2/1, 8/6, 7/7, 14/14, or Custom) and the first day of a swing. The sheet builds 12 months of on-swing, R&R and pay dates."),
        ("2", "Tell it how many days after the last day on swing your pay usually lands. If you're not sure, check a recent payslip."),
        ("3", "Pay per swing tab: pick how you'll enter pay. Best option is your actual take-home (net) from a payslip. There's an optional hourly estimate — it's a rough guide only, not a tax calculation."),
        ("4", "Pay-Split tab: give every swing a job — bills, home/family, savings, offset, fun, and a buffer for the swing off. Use % or a fixed $ amount. The sheet checks the split adds to 100%."),
        ("5", "Monthly Budget tab: type your home bills (rent/mortgage, groceries, insurance, school, rego). FIFO pay is lumpy — some months get one pay, some get two. This tab shows the tight ones."),
        ("6", "Swing Expenses tab: flights (if you pay them), airport parking, travel-day food, camp extras. Tick Yes if the company pays it so it stays at $0."),
        ("7", "Savings Goals tab: optional. Name a target, what you've already got, and how much you'll put in each swing."),
    ]
    r = 6
    for num, text in steps_setup:
        ws.cell(r, 2, num).font = font_orange
        ws.cell(r, 2).alignment = center
        ws.cell(r, 3, text).font = font_body
        ws.cell(r, 3).alignment = left
        ws.row_dimensions[r].height = 36
        r += 1

    section_bar(ws, 14, 2, 3, "EACH PAY DAY")
    each = [
        ("8", "If a swing was different (overtime, a short swing, unpaid travel), type the actual take-home in the Pay override column on Roster Setup. Leave it blank to use your standard planning pay."),
        ("9", "On the Pay-Split tab, move the dollar amounts into each account when the pay lands — so the house isn't waiting on the next swing."),
        ("10", "Glance at Monthly Budget. If a month is in the red, that's your heads-up to lean on the buffer rather than the savings or bills bucket."),
    ]
    r = 15
    for num, text in each:
        ws.cell(r, 2, num).font = font_orange
        ws.cell(r, 2).alignment = center
        ws.cell(r, 3, text).font = font_body
        ws.cell(r, 3).alignment = left
        ws.row_dimensions[r].height = 36
        r += 1

    section_bar(ws, 19, 2, 3, "COLOUR KEY")
    ws["B20"] = ""
    ws["B20"].fill = fill_yellow
    ws["B20"].border = border
    ws["C20"] = "Yellow cells = you type here.    Grey cells = formulas, locked so they don't get wiped.    Orange tint = example data, type over it."
    ws["C20"].font = font_body
    ws["C20"].alignment = left
    ws.merge_cells("C21:C21")
    ws["C21"] = "Sheets are protected WITHOUT a password. Review > Unprotect Sheet if you want to change the layout. Don't type over grey formula cells."
    ws["C21"].font = font_body
    ws.row_dimensions[20].height = 22
    ws.row_dimensions[21].height = 22

    section_bar(ws, 23, 2, 3, "GOOGLE SHEETS")
    ws["C24"] = "Upload the .xlsx to Google Drive > right-click > Open with > Google Sheets (or File > Import). Formulas and dropdowns come across. Sheet protection and print areas don't — so print with File > Print > 'Current sheet', A4, Fit to width."
    ws["C24"].font = font_body
    ws["C24"].alignment = left
    ws.row_dimensions[24].height = 40

    section_bar(ws, 26, 2, 3, "THE FINE PRINT")
    ws["C27"] = (
        "This is a general planning template, not financial, tax or legal advice, and it's not made or endorsed by the ATO, ASIC or any employer. "
        "The hourly estimate is a rough guide only — it does not calculate tax, super, HECS, or FIFO allowances. Use your payslip take-home if you have it. "
        "You're responsible for your own budget and money decisions. Free, independent guidance: moneysmart.gov.au. If you're unsure, talk to a qualified adviser or registered tax agent."
    )
    ws["C27"].font = font_small_dark
    ws["C27"].alignment = left_top
    ws.row_dimensions[27].height = 62

    section_bar(ws, 29, 2, 3, "SNAPSHOT  (fills itself in once the other tabs have numbers)")
    labels = [
        (30, "Planning pay (each swing)", '=IF(PlanningPay="","Set this on the Pay per swing tab",PlanningPay)', AUD),
        (31, "Split status", '=IF(ISBLANK(SplitStatus),"Set this on the Pay-Split tab",SplitStatus)', None),
        (32, "Income landing in these 12 months", '=IF(IncomeYear="","",IncomeYear)', AUD),
        (33, "Year surplus / shortfall", '=IF(YearSurplus="","",YearSurplus)', AUD),
        (34, "Tightest month", '=IF(TightestMonth="","",TightestMonth)', None),
    ]
    for r, lab, formula, fmt in labels:
        ws.cell(r, 2, lab).font = font_label
        ws.cell(r, 2).alignment = left
        ws.cell(r, 3, formula)
        style_formula(ws.cell(r, 3), fmt=fmt)
        ws.row_dimensions[r].height = 20

    footer_row(ws, 36, 2, 3)
    thin_page(ws, "FIFO Swing Planner — Quick Start", area="$B$1:$C$36", fit_height=1)
    protect_sheet(ws)
    return ws
