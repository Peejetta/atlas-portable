"""Monthly Budget tab."""
from openpyxl.styles import Font, Alignment, Protection
from openpyxl.formatting.rule import CellIsRule
from styles import *
from constants import *


def write_budget(wb):
    ws = wb.create_sheet("Monthly Budget", 4)
    ws.sheet_properties.tabColor = NAVY
    set_col_widths(ws, [2.2, 36, 14, 16, 16, 16, 16, 18, 18, 14, 22, 16, 14, 28, 14, 14])
    apply_header_bar(ws, 1, 2, 16, "Monthly Budget")
    ws.merge_cells("B2:P2")
    ws["B2"] = "FIFO pay doesn't land in neat monthly chunks. This tab lines up which swings hit which month, against your home bills and swing costs, and shows the surplus or shortfall."
    ws["B2"].font = Font(name="Arial", size=10, color=MUTED)
    ws["B2"].alignment = left
    ws.row_dimensions[2].height = 28
    ws.merge_cells("B3:P3")
    ws["B3"] = "EXAMPLE DATA in orange — type over the bills. The example is a household with a mortgage, school fees in January and July, and car rego in February, so you can see a 1-pay month come up short."
    ws["B3"].font = font_banner
    ws["B3"].fill = fill_example
    for c in range(2, 17):
        ws.cell(3, c).fill = fill_example

    section_bar(ws, 5, 2, 16, "THIS 12-MONTH WINDOW")
    kpis = [
        (2, 3, "Income landing in these 12 months", "=IncomeYear"),
        (4, 5, "Home bills (these 12 months)", "=HomeBillsYear"),
        (6, 7, "Swing costs (these 12 months)", "=SwingCostsYear"),
        (8, 9, "Year surplus / shortfall", "=YearSurplus"),
    ]
    for c1, c2, lab, formula in kpis:
        ws.merge_cells(start_row=6, start_column=c1, end_row=6, end_column=c2)
        ws.cell(6, c1, lab).font = font_kpi_sm
        ws.cell(6, c1).fill = fill_light
        ws.cell(6, c1).alignment = center
        for c in range(c1, c2 + 1):
            ws.cell(6, c).fill = fill_light
            ws.cell(6, c).protection = locked
        ws.merge_cells(start_row=7, start_column=c1, end_row=7, end_column=c2)
        ws.cell(7, c1, formula)
        style_formula(ws.cell(7, c1), fmt=AUD, align=center)
        ws.cell(7, c1).font = font_kpi
        for c in range(c1, c2 + 1):
            ws.cell(7, c).fill = fill_grey
            ws.cell(7, c).protection = locked
    ws.row_dimensions[6].height = 18
    ws.row_dimensions[7].height = 26

    ws["B8"] = "Starting buffer (optional)"
    ws["B8"].font = font_label
    ws.merge_cells("B8:C8")
    ws["D8"] = EXAMPLE_BUFFER
    style_input(ws["D8"], example=True, fmt=AUD)
    ws["E8"] = "Tightest month"
    ws["E8"].font = font_label
    ws["E8"].alignment = right
    ws.merge_cells("F8:G8")
    ws["F8"] = "=N8"
    style_formula(ws["F8"], align=center)
    ws["F8"].font = font_kpi
    ws.merge_cells("H8:I8")
    ws["H8"] = "Cash already set aside at the start of this window, for the running balance. Type 0 to see the months raw."
    ws["H8"].font = font_small
    ws["H8"].alignment = left

    section_bar(ws, 10, 2, 8, "HOME BILLS  (the house, not camp)")
    bill_headers = ["Item", "Amount", "Frequency", "Due month (1=Jan)", "2nd due month", "Amount this window", "Notes"]
    for i, h in enumerate(bill_headers, 2):
        ws.cell(11, i, h)
    style_header_row(ws, 11, 2, 8)

    first_b = 12
    for i, (item, amt, freq, due, due2, notes, is_ex) in enumerate(BILLS):
        r = first_b + i
        if item:
            ws.cell(r, 2, item)
            style_input(ws.cell(r, 2), example=is_ex)
        else:
            style_input(ws.cell(r, 2), example=False)
        if amt is not None:
            ws.cell(r, 3, amt)
            style_input(ws.cell(r, 3), example=is_ex, fmt=AUD)
        else:
            style_input(ws.cell(r, 3), example=False, fmt=AUD)
        ws.cell(r, 4, freq)
        style_input(ws.cell(r, 4), example=is_ex if item else False)
        ws.cell(r, 4).alignment = center
        if due:
            ws.cell(r, 5, due)
            style_input(ws.cell(r, 5), example=is_ex, fmt=INT)
        else:
            style_input(ws.cell(r, 5), example=False, fmt=INT)
        ws.cell(r, 5).alignment = center
        if due2:
            ws.cell(r, 6, due2)
            style_input(ws.cell(r, 6), example=is_ex, fmt=INT)
        else:
            style_input(ws.cell(r, 6), example=False, fmt=INT)
        ws.cell(r, 6).alignment = center
        ws.cell(
            r,
            7,
            f'=IF(OR(B{r}="",C{r}=""),"",'
            f'IF(D{r}="Weekly",C{r}*52,'
            f'IF(D{r}="Fortnightly",C{r}*26,'
            f'IF(D{r}="Monthly",C{r}*12,'
            f'IF(D{r}="Quarterly",C{r}*4,'
            f'IF(D{r}="Twice a year",C{r}*2,'
            f'IF(OR(D{r}="Annual",D{r}="One-off"),C{r},0)))))))',
        )
        style_formula(ws.cell(r, 7), fmt=AUD, align=right)
        if notes:
            ws.cell(r, 8, notes)
            style_input(ws.cell(r, 8), example=is_ex)
        else:
            style_input(ws.cell(r, 8), example=False)
        ws.row_dimensions[r].height = 18

    last_b = first_b + N_BILLS - 1
    tot_b = last_b + 1
    ws.merge_cells(start_row=tot_b, start_column=2, end_row=tot_b, end_column=6)
    ws.cell(tot_b, 2, "HOME BILLS TOTAL — these 12 months")
    ws.cell(tot_b, 2).font = font_white
    for c in range(2, 7):
        ws.cell(tot_b, c).fill = fill_navy
        ws.cell(tot_b, c).protection = locked
    ws.cell(tot_b, 7, f"=SUM(G{first_b}:G{last_b})")
    style_formula(ws.cell(tot_b, 7), fmt=AUD, align=right)
    ws.cell(tot_b, 7).font = font_white
    ws.cell(tot_b, 7).fill = fill_navy
    ws.cell(tot_b, 8).fill = fill_navy

    ws.merge_cells(start_row=tot_b + 1, start_column=2, end_row=tot_b + 1, end_column=8)
    ws.cell(
        tot_b + 1,
        2,
        "Weekly and fortnightly amounts are converted to a year (x52 or x26) and spread evenly across the 12 months. Quarterly, twice-a-year, annual and one-off bills land in the due month(s) you type (1 = January ... 12 = December), so they show the lump.",
    )
    ws.cell(tot_b + 1, 2).font = font_small
    ws.row_dimensions[tot_b + 1].height = 28

    m_header = tot_b + 3
    section_bar(ws, m_header, 2, 9, "MONTH BY MONTH")
    ws.merge_cells(start_row=m_header + 1, start_column=2, end_row=m_header + 1, end_column=9)
    ws.cell(m_header + 1, 2, "Income and per-swing costs follow the pay date on Roster Setup. Annual swing costs (e.g. work gear) land in their due month. 'Other adjustment' is there if you need to park a one-off that isn't in the lists above.")
    ws.cell(m_header + 1, 2).font = font_small

    col_h = m_header + 2
    pretty = ["Month", "Pays landing", "Income", "Home bills", "Swing costs", "Other adjustment", "Surplus / shortfall", "Running balance"]
    for i, h in enumerate(pretty, 2):
        ws.cell(col_h, i, h)
    style_header_row(ws, col_h, 2, 9)

    first_m = col_h + 1
    br = f"$B${first_b}:$B${last_b}"
    cr = f"$C${first_b}:$C${last_b}"
    dr = f"$D${first_b}:$D${last_b}"
    er = f"$E${first_b}:$E${last_b}"
    fr = f"$F${first_b}:$F${last_b}"
    roster_g = f"'Roster Setup'!$G$20:$G${19+N_SWINGS}"
    roster_h = f"'Roster Setup'!$H$20:$H${19+N_SWINGS}"
    roster_j = f"'Roster Setup'!$J$20:$J${19+N_SWINGS}"
    roster_m = f"'Roster Setup'!$M$20:$M${19+N_SWINGS}"
    exp_h = f"'Swing Expenses'!$H$10:$H${9+N_EXPENSES}"
    exp_d = f"'Swing Expenses'!$D$10:$D${9+N_EXPENSES}"
    exp_f = f"'Swing Expenses'!$F$10:$F${9+N_EXPENSES}"
    exp_e = f"'Swing Expenses'!$E$10:$E${9+N_EXPENSES}"

    for i in range(12):
        r = first_m + i
        if i == 0:
            ws.cell(r, 2, '=IF(BudgetStart="","",BudgetStart)')
        else:
            ws.cell(r, 2, f'=IF(B{r-1}="","",EDATE(B{r-1},1))')
        style_formula(ws.cell(r, 2), fmt=MONTH, align=center)

        ws.cell(r, 3, f'=IF(B{r}="","",COUNTIFS({roster_g},">="&B{r},{roster_g},"<"&EDATE(B{r},1),{roster_j},1))')
        style_formula(ws.cell(r, 3), fmt=INT, align=center)

        ws.cell(r, 4, f'=IF(B{r}="","",SUMIFS({roster_h},{roster_g},">="&B{r},{roster_g},"<"&EDATE(B{r},1),{roster_j},1))')
        style_formula(ws.cell(r, 4), fmt=AUD, align=right)

        mn = f"MONTH(B{r})"
        even = (
            f'SUMPRODUCT(({br}<>"")*({cr}<>"")*(({dr}="Monthly")*({cr})+({dr}="Weekly")*({cr}*52/12)+({dr}="Fortnightly")*({cr}*26/12)))'
        )
        quarterly = (
            f'SUMPRODUCT(({br}<>"")*({cr}<>"")*({dr}="Quarterly")*({er}<>"")*(MOD(({mn}-N({er})+12),3)=0)*({cr}))'
        )
        twice = (
            f'SUMPRODUCT(({br}<>"")*({cr}<>"")*({dr}="Twice a year")*({er}<>"")*({mn}=N({er}))*({cr}))'
            f'+SUMPRODUCT(({br}<>"")*({cr}<>"")*({dr}="Twice a year")*({fr}<>"")*({mn}=N({fr}))*({cr}))'
        )
        annual = (
            f'SUMPRODUCT(({br}<>"")*({cr}<>"")*((({dr}="Annual")+({dr}="One-off"))>0)*({er}<>"")*({mn}=N({er}))*({cr}))'
        )
        ws.cell(r, 5, f'=IF(B{r}="","",{even}+{quarterly}+{annual}+{twice})')
        style_formula(ws.cell(r, 5), fmt=AUD, align=right)

        # Per-pay swing costs + annual/one-off expenses due this month (company-paid already $0 in col H)
        # Note: exp col H for annual is the full year amount, so SUMIFS by due month is correct.
        # Need to exclude company paid - already 0 in H when Yes.
        ws.cell(
            r,
            6,
            f'=IF(B{r}="","",SUMIFS({roster_m},{roster_g},">="&B{r},{roster_g},"<"&EDATE(B{r},1),{roster_j},1)'
            f'+SUMPRODUCT(({exp_d}="Annual")*({exp_f}={mn})*({exp_h}))'
            f'+SUMPRODUCT(({exp_d}="One-off")*({exp_f}={mn})*({exp_h})))',
        )
        style_formula(ws.cell(r, 6), fmt=AUD, align=right)

        style_input(ws.cell(r, 7), example=False, fmt=AUD)
        ws.cell(r, 7).value = None

        ws.cell(r, 8, f'=IF(B{r}="","",D{r}-E{r}-F{r}+N(G{r}))')
        style_formula(ws.cell(r, 8), fmt=AUD, align=right)

        if i == 0:
            ws.cell(r, 9, f'=IF(B{r}="","",N($D$8)+H{r})')
        else:
            ws.cell(r, 9, f'=IF(B{r}="","",I{r-1}+H{r})')
        style_formula(ws.cell(r, 9), fmt=AUD, align=right)
        ws.row_dimensions[r].height = 20

    last_m = first_m + 11
    tot_m = last_m + 1
    ws.cell(tot_m, 2, "TOTAL — 12 months")
    ws.cell(tot_m, 2).font = font_white
    for c in range(2, 10):
        ws.cell(tot_m, c).fill = fill_navy
        ws.cell(tot_m, c).protection = locked
        ws.cell(tot_m, c).font = font_white
    ws.cell(tot_m, 3, f"=SUM(C{first_m}:C{last_m})")
    style_formula(ws.cell(tot_m, 3), fmt=INT, align=center)
    ws.cell(tot_m, 3).font = font_white
    ws.cell(tot_m, 3).fill = fill_navy
    for c, src in ((4, "D"), (5, "E"), (6, "F"), (7, "G"), (8, "H")):
        ws.cell(tot_m, c, f"=SUM({src}{first_m}:{src}{last_m})")
        style_formula(ws.cell(tot_m, c), fmt=AUD, align=right)
        ws.cell(tot_m, c).font = font_white
        ws.cell(tot_m, c).fill = fill_navy
    ws.cell(tot_m, 9, f"=I{last_m}")
    style_formula(ws.cell(tot_m, 9), fmt=AUD, align=right)
    ws.cell(tot_m, 9).font = font_white
    ws.cell(tot_m, 9).fill = fill_navy

    ws["K8"] = "Tightest month (helper)"
    ws["K8"].font = font_small
    ws["L8"] = f'=IF(COUNT(H{first_m}:H{last_m})=0,"",INDEX(B{first_m}:B{last_m},MATCH(MIN(H{first_m}:H{last_m}),H{first_m}:H{last_m},0)))'
    style_formula(ws["L8"], fmt=MONTH, align=center)
    ws["M8"] = f'=IF(COUNT(H{first_m}:H{last_m})=0,"",MIN(H{first_m}:H{last_m}))'
    style_formula(ws["M8"], fmt=AUD, align=right)
    ws["N8"] = '=IF(OR(L8="",M8=""),"",TEXT(L8,"MMM YYYY")&"  "&TEXT(M8,"$#,##0.00"))'
    style_formula(ws["N8"])

    ws.conditional_formatting.add(
        f"H{first_m}:H{last_m}",
        CellIsRule(operator="lessThan", formula=["0"], fill=fill_red_bg, font=font_warn),
    )
    ws.conditional_formatting.add(
        f"I{first_m}:I{last_m}",
        CellIsRule(operator="lessThan", formula=["0"], fill=fill_red_bg, font=font_warn),
    )
    ws.conditional_formatting.add(
        f"H{first_m}:H{last_m}",
        CellIsRule(operator="greaterThan", formula=["0"], fill=fill_green_bg),
    )
    ws.conditional_formatting.add(
        "K7:M7",
        CellIsRule(operator="lessThan", formula=["0"], fill=fill_red_bg, font=font_warn),
    )

    dv_freq = dv_list("Lists!$G$17:$G$23")
    dv_freq.add(f"D{first_b}:D{last_b}")
    ws.add_data_validation(dv_freq)
    dv_mon = dv_list("Lists!$G$32:$G$43")
    dv_mon.add(f"E{first_b}:F{last_b}")
    ws.add_data_validation(dv_mon)

    footer_row(ws, tot_m + 2, 2, 9, FOOTER + "  Running balance is simple addition, not a forecast of your bank account.")
    ws.freeze_panes = f"C{first_m}"
    thin_page(ws, "FIFO Swing Planner — Monthly Budget", landscape=True, area=f"$B$1:$I${tot_m+2}")
    protect_sheet(ws)
    return ws, first_b, last_b, tot_b, first_m, last_m, tot_m
