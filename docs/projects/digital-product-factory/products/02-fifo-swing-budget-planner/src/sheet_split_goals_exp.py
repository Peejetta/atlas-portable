"""Pay-Split, Savings Goals and Swing Expenses tabs."""
from openpyxl.styles import Font, Alignment, Protection
from openpyxl.formatting.rule import FormulaRule, CellIsRule, DataBarRule
from styles import *
from constants import *


def write_split(wb):
    ws = wb.create_sheet("Pay-Split", 3)
    ws.sheet_properties.tabColor = GREEN
    set_col_widths(ws, [2.2, 6, 26, 14, 14, 16, 14, 48])
    apply_header_bar(ws, 1, 2, 8, "Pay-Split")
    ws.merge_cells("B2:H2")
    ws["B2"] = "Give each swing's pay a job before the leftover looks spendable. Use a % of the pay, or a fixed $ amount, and mix them if you want. The sheet checks the split adds to 100%."
    ws["B2"].font = Font(name="Arial", size=10, color=MUTED)
    ws["B2"].alignment = left
    ws.row_dimensions[2].height = 28
    ws.merge_cells("B3:H3")
    ws["B3"] = "EXAMPLE DATA in orange — type over the bucket names and the numbers. This split is an illustration, not a recommended budget."
    ws["B3"].font = font_banner
    ws["B3"].fill = fill_example
    for c in range(2, 9):
        ws.cell(3, c).fill = fill_example

    ws["B5"] = "Planning pay this uses"
    ws["B5"].font = font_label
    ws.merge_cells("B5:C5")
    ws["D5"] = '=IF(PlanningPay="","Set this on the Pay per swing tab",PlanningPay)'
    style_formula(ws["D5"], fmt=AUD, align=right)
    ws["D5"].font = font_kpi
    ws["E5"] = "From the Pay per swing tab. Overrides on individual swings don't change this standard split."
    ws["E5"].font = font_small
    ws.merge_cells("E5:H5")

    ws["B6"] = "Split status"
    ws["B6"].font = font_label
    ws.merge_cells("B6:C6")
    # total row will be 17 (buckets 10-16)
    first = 10
    last_b = first + N_BUCKETS - 1  # 16
    total_row = last_b + 1  # 17
    leftover_row = total_row + 1  # 18
    ws["D6"] = (
        f'=IF(OR(D5="",D5=0),"Add a planning pay first",'
        f'IF(ABS(F{total_row}-D5)<0.005,"Splits add to 100%",'
        f'IF(F{total_row}>D5,"Splits don\'t add to 100% — you\'re over by "&TEXT(F{total_row}-D5,"$#,##0.00"),'
        f'"Splits don\'t add to 100% — you\'re under by "&TEXT(D5-F{total_row},"$#,##0.00"))))'
    )
    style_formula(ws["D6"])
    ws.merge_cells("D6:H6")
    ws.row_dimensions[6].height = 22

    section_bar(ws, 8, 2, 8, "THE BUCKETS")
    headers = ["#", "Bucket", "Type (% or $)", "Value", "$ this swing", "% of pay", "Where it goes (notes)"]
    for i, h in enumerate(headers, 2):
        ws.cell(9, i, h)
    style_header_row(ws, 9, 2, 8)

    for i, (name, typ, val, notes) in enumerate(BUCKETS):
        r = first + i
        ws.cell(r, 2, i + 1)
        style_formula(ws.cell(r, 2), fmt=INT, align=center)
        if name:
            ws.cell(r, 3, name)
            style_input(ws.cell(r, 3), example=True)
            ws.cell(r, 4, typ)
            style_input(ws.cell(r, 4), example=True)
            ws.cell(r, 5, val)
            style_input(ws.cell(r, 5), example=True, fmt=NUM)
            ws.cell(r, 8, notes)
            style_input(ws.cell(r, 8), example=True)
        else:
            style_input(ws.cell(r, 3), example=False)
            style_input(ws.cell(r, 4), example=False)
            style_input(ws.cell(r, 5), example=False, fmt=NUM)
            style_input(ws.cell(r, 8), example=False)
        ws.cell(r, 4).alignment = center
        ws.cell(r, 5).alignment = center
        ws.cell(
            r,
            6,
            f'=IF(OR($D$5="",AND(C{r}="",E{r}="")),"",'
            f'IF(D{r}="$",N(E{r}),'
            f'IF(D{r}="%",$D$5*IF(N(E{r})>1,N(E{r})/100,N(E{r})),0)))',
        )
        style_formula(ws.cell(r, 6), fmt=AUD, align=right)
        ws.cell(r, 7, f'=IF(OR(F{r}="",$D$5=0,$D$5=""),"",F{r}/$D$5)')
        style_formula(ws.cell(r, 7), fmt=PCT1, align=center)
        ws.row_dimensions[r].height = 22

    ws.merge_cells(start_row=total_row, start_column=2, end_row=total_row, end_column=5)
    ws.cell(total_row, 2, "TOTAL allocated")
    for c in range(2, 6):
        ws.cell(total_row, c).fill = fill_navy
        ws.cell(total_row, c).font = font_white
        ws.cell(total_row, c).protection = locked
    ws.cell(total_row, 6, f"=SUM(F{first}:F{last_b})")
    style_formula(ws.cell(total_row, 6), fmt=AUD, align=right)
    ws.cell(total_row, 6).font = font_white
    ws.cell(total_row, 6).fill = fill_navy
    ws.cell(total_row, 7, f'=IF(OR($D$5="",$D$5=0),"",F{total_row}/$D$5)')
    style_formula(ws.cell(total_row, 7), fmt=PCT1, align=center)
    ws.cell(total_row, 7).font = font_white
    ws.cell(total_row, 7).fill = fill_navy
    ws.cell(total_row, 8).fill = fill_navy

    ws.merge_cells(start_row=leftover_row, start_column=2, end_row=leftover_row, end_column=5)
    ws.cell(leftover_row, 2, "Left unallocated (should be $0.00)")
    ws.cell(leftover_row, 2).font = font_label
    ws.cell(leftover_row, 6, f'=IF($D$5="","",$D$5-F{total_row})')
    style_formula(ws.cell(leftover_row, 6), fmt=AUD, align=right)
    ws.merge_cells(start_row=leftover_row, start_column=7, end_row=leftover_row, end_column=8)
    ws.cell(leftover_row, 7, "A little rounding of 1-2 cents is fine. Anything more, tweak a bucket.")
    ws.cell(leftover_row, 7).font = font_small

    ws.conditional_formatting.add(
        "D6:H6",
        FormulaRule(formula=['ISNUMBER(SEARCH("add to 100%",D6))'], fill=fill_green_bg, font=font_ok),
    )
    ws.conditional_formatting.add(
        "D6:H6",
        FormulaRule(formula=['ISNUMBER(SEARCH("don\'t add",D6))'], fill=fill_red_bg, font=font_warn),
    )
    ws.conditional_formatting.add(
        f"F{leftover_row}",
        FormulaRule(formula=[f"ABS(F{leftover_row})>=0.005"], fill=fill_red_bg, font=font_warn),
    )
    ws.conditional_formatting.add(
        f"F{leftover_row}",
        FormulaRule(formula=[f'AND(F{leftover_row}<>"",ABS(F{leftover_row})<0.005)'], fill=fill_green_bg, font=font_ok),
    )

    card_row = leftover_row + 2  # 20
    section_bar(ws, card_row, 2, 8, "WHAT TO TRANSFER ON PAYDAY")
    ws.merge_cells(start_row=card_row + 1, start_column=2, end_row=card_row + 1, end_column=8)
    ws.cell(card_row + 1, 2, "Set up a transfer to each account when the pay lands, if you can — that way the house isn't waiting on the next swing.")
    ws.cell(card_row + 1, 2).font = font_small

    list_r = card_row + 3  # 23
    ws.cell(list_r, 3, "Bucket")
    ws.cell(list_r, 4, "Transfer this swing")
    ws.merge_cells(start_row=list_r, start_column=4, end_row=list_r, end_column=5)
    ws.merge_cells(start_row=list_r, start_column=6, end_row=list_r, end_column=7)
    ws.cell(list_r, 6, "Over a year of pays in the window")
    style_header_row(ws, list_r, 3, 7)
    for i in range(N_BUCKETS):
        r = list_r + 1 + i
        src = first + i
        ws.cell(r, 3, f'=IF(C{src}="","",C{src})')
        style_formula(ws.cell(r, 3))
        ws.cell(r, 4, f'=IF(C{src}="","",F{src})')
        style_formula(ws.cell(r, 4), fmt=AUD, align=right)
        ws.cell(r, 4).font = font_kpi
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        ws.cell(r, 5).fill = fill_grey
        ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=7)
        ws.cell(r, 6, f'=IF(OR(C{src}="",F{src}="",PayCountWindow=""),"",F{src}*PayCountWindow)')
        style_formula(ws.cell(r, 6), fmt=AUD, align=right)
        ws.cell(r, 7).fill = fill_grey
        ws.row_dimensions[r].height = 24

    help_r = list_r + N_BUCKETS + 2
    ws.merge_cells(start_row=help_r, start_column=2, end_row=help_r, end_column=8)
    ws.cell(
        help_r,
        2,
        "Tip: if you mix % and $, the percentages apply to the full planning pay (not the leftover after the $ buckets). The total of every bucket still needs to equal the planning pay.",
    )
    ws.cell(help_r, 2).font = font_small
    ws.row_dimensions[help_r].height = 28

    ws.merge_cells(start_row=help_r + 1, start_column=2, end_row=help_r + 1, end_column=8)
    ws.cell(
        help_r + 1,
        2,
        "For a % bucket, type 22 for 22% (or 0.22 — both work). For a $ bucket, type the dollar amount (e.g. 500). Rename any bucket to suit (e.g. 'Board for the kids', 'Shares', 'Visa debt').",
    )
    ws.cell(help_r + 1, 2).font = font_small
    ws.row_dimensions[help_r + 1].height = 28

    dv_type = dv_list("Lists!$G$9:$G$10")
    dv_type.add(f"D{first}:D{last_b}")
    ws.add_data_validation(dv_type)

    footer_row(ws, help_r + 3, 2, 8)
    thin_page(ws, "FIFO Swing Planner — Pay-Split", area=f"$B$1:$H${help_r+3}")
    protect_sheet(ws)
    return ws, total_row, leftover_row


def write_goals(wb):
    ws = wb.create_sheet("Savings Goals", 5)
    ws.sheet_properties.tabColor = GREEN
    set_col_widths(ws, [2.2, 36, 16, 16, 16, 14, 16, 14, 18, 36])
    apply_header_bar(ws, 1, 2, 10, "Savings Goals")
    ws.merge_cells("B2:J2")
    ws["B2"] = "Optional. Name a target, what you've already got, and how much you'll put in each swing. The dates are just maths (remaining divided by each swing, along your pay dates) — not a promise and not financial advice."
    ws["B2"].font = Font(name="Arial", size=10, color=MUTED)
    ws["B2"].alignment = left
    ws.row_dimensions[2].height = 32
    ws.merge_cells("B3:J3")
    ws["B3"] = "EXAMPLE DATA in orange — type over it. These targets are an illustration, not a recommended savings plan."
    ws["B3"].font = font_banner
    ws["B3"].fill = fill_example
    for c in range(2, 11):
        ws.cell(3, c).fill = fill_example

    ws["B5"] = "Savings bucket each swing (from Pay-Split, for reference)"
    ws["B5"].font = font_label
    ws.merge_cells("B5:C5")
    ws["D5"] = '=IFERROR(INDEX(\'Pay-Split\'!$F$10:$F$16,MATCH("Savings",\'Pay-Split\'!$C$10:$C$16,0)),"")'
    style_formula(ws["D5"], fmt=AUD, align=right)
    ws.merge_cells("E5:J5")
    ws["E5"] = "This is whatever the 'Savings' row on Pay-Split works out to. Your goal contributions below can be more or less than this — the check at the bottom will flag it."
    ws["E5"].font = font_small

    headers = [
        "Goal", "Target $", "Already saved", "$ each swing", "Progress",
        "Still needed", "Swings to go", "Est. date if you keep this up", "Notes",
    ]
    for i, h in enumerate(headers, 2):
        ws.cell(7, i, h)
    style_header_row(ws, 7, 2, 10)

    first = 8
    for i, (name, target, saved, each, notes) in enumerate(GOALS):
        r = first + i
        if name:
            ws.cell(r, 2, name)
            style_input(ws.cell(r, 2), example=True)
            ws.cell(r, 3, target)
            style_input(ws.cell(r, 3), example=True, fmt=AUD)
            ws.cell(r, 4, saved)
            style_input(ws.cell(r, 4), example=True, fmt=AUD)
            ws.cell(r, 5, each)
            style_input(ws.cell(r, 5), example=True, fmt=AUD)
            ws.cell(r, 10, notes)
            style_input(ws.cell(r, 10), example=True)
        else:
            style_input(ws.cell(r, 2), example=False)
            style_input(ws.cell(r, 3), example=False, fmt=AUD)
            style_input(ws.cell(r, 4), example=False, fmt=AUD)
            style_input(ws.cell(r, 5), example=False, fmt=AUD)
            style_input(ws.cell(r, 10), example=False)

        ws.cell(r, 6, f'=IF(OR(B{r}="",C{r}="",C{r}=0),"",N(D{r})/C{r})')
        style_formula(ws.cell(r, 6), fmt=PCT1, align=center)
        ws.cell(r, 7, f'=IF(OR(B{r}="",C{r}=""),"",MAX(0,C{r}-N(D{r})))')
        style_formula(ws.cell(r, 7), fmt=AUD, align=right)
        ws.cell(r, 8, f'=IF(OR(B{r}="",C{r}=""),"",IF(G{r}<=0,0,IF(N(E{r})<=0,"Add a $ each swing",ROUNDUP(G{r}/E{r},0))))')
        style_formula(ws.cell(r, 8), align=center)
        ws.cell(
            r,
            9,
            f'=IF(OR(B{r}="",C{r}=""),"",'
            f'IF(G{r}<=0,"Reached",'
            f'IF(OR(E{r}="",E{r}<=0),"",'
            f'IF(\'Roster Setup\'!H11="","",\'Roster Setup\'!H11+(\'Roster Setup\'!H8)*N(H{r}-1)))))',
        )
        style_formula(ws.cell(r, 9), fmt=DATE, align=center)
        ws.row_dimensions[r].height = 20

    last = first + N_GOALS - 1
    tot = last + 1
    ws.cell(tot, 2, "TOTAL")
    for c in (2, 8, 9, 10):
        ws.cell(tot, c).fill = fill_navy
        ws.cell(tot, c).font = font_white
        ws.cell(tot, c).protection = locked
    for c, src, fmt in ((3, "C", AUD), (4, "D", AUD), (5, "E", AUD), (7, "G", AUD)):
        ws.cell(tot, c, f"=SUM({src}{first}:{src}{last})")
        style_formula(ws.cell(tot, c), fmt=fmt, align=right)
        ws.cell(tot, c).font = font_white
        ws.cell(tot, c).fill = fill_navy
    ws.cell(tot, 6, f'=IF(C{tot}=0,"",D{tot}/C{tot})')
    style_formula(ws.cell(tot, 6), fmt=PCT1, align=center)
    ws.cell(tot, 6).font = font_white
    ws.cell(tot, 6).fill = fill_navy

    ws.merge_cells(start_row=tot + 2, start_column=2, end_row=tot + 2, end_column=10)
    ws.cell(tot + 2, 2, "Contributions vs the Savings bucket")
    ws.cell(tot + 2, 2).font = font_section
    for c in range(2, 11):
        ws.cell(tot + 2, c).fill = fill_navy
        ws.cell(tot + 2, c).protection = locked

    ws["B21"] = "Total $ each swing toward these goals"
    ws["B21"].font = font_label
    ws.merge_cells("B21:C21")
    ws["D21"] = f"=E{tot}"
    style_formula(ws["D21"], fmt=AUD, align=right)
    ws["B22"] = "Savings bucket each swing"
    ws["B22"].font = font_label
    ws.merge_cells("B22:C22")
    ws["D22"] = "=D5"
    style_formula(ws["D22"], fmt=AUD, align=right)
    ws["B23"] = "Difference"
    ws["B23"].font = font_label
    ws.merge_cells("B23:C23")
    ws["D23"] = '=IF(OR(D21="",D22=""),"",D22-D21)'
    style_formula(ws["D23"], fmt=AUD, align=right)
    ws.merge_cells("E21:J23")
    ws["E21"] = (
        '=IF(OR(D21="",D22=""),"",'
        'IF(D21>D22,"Your goals add up to more per swing than the Savings bucket on Pay-Split. Lift that bucket, trim a goal, or use another bucket (e.g. Offset) to make up the gap.",'
        'IF(D21=D22,"Your goal contributions match the Savings bucket.",'
        '"You\'ve got "&TEXT(D22-D21,"$#,##0.00")&" of the Savings bucket not yet allocated to a goal — that\'s fine.")))'
    )
    style_formula(ws["E21"])
    ws["E21"].alignment = left_top

    ws.conditional_formatting.add(
        f"F{first}:F{last}",
        DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=GREEN, showValue=True, minLength=None, maxLength=None),
    )
    ws.conditional_formatting.add(
        f"F{first}:F{last}",
        CellIsRule(operator="greaterThanOrEqual", formula=["1"], fill=fill_green_bg, font=font_ok),
    )
    ws.conditional_formatting.add(
        "D23",
        CellIsRule(operator="lessThan", formula=["0"], fill=fill_red_bg, font=font_warn),
    )

    footer_row(ws, 25, 2, 10)
    thin_page(ws, "FIFO Swing Planner — Savings Goals", landscape=True, area="$B$1:$J$25")
    protect_sheet(ws)
    return ws


def write_expenses(wb):
    ws = wb.create_sheet("Swing Expenses", 6)
    ws.sheet_properties.tabColor = ORANGE
    set_col_widths(ws, [2.2, 40, 16, 18, 16, 16, 18, 22, 42])
    apply_header_bar(ws, 1, 2, 9, "Swing Expenses")
    ws.merge_cells("B2:I2")
    ws["B2"] = "The costs of getting to site and being on swing: flights (if you pay them), airport parking, travel-day food, camp extras. If the company pays it, set Company pays? to Yes and it stays at $0."
    ws["B2"].font = Font(name="Arial", size=10, color=MUTED)
    ws["B2"].alignment = left
    ws.row_dimensions[2].height = 28
    ws.merge_cells("B3:I3")
    ws["B3"] = "EXAMPLE DATA in orange — type over it. This example assumes flights are company-paid and you cover parking, transfers, travel-day food and camp extras."
    ws["B3"].font = font_banner
    ws["B3"].fill = fill_example
    for c in range(2, 10):
        ws.cell(3, c).fill = fill_example

    section_bar(ws, 5, 2, 9, "COSTS OF BEING ON SWING")

    ws["B6"] = "Per-swing costs (every swing + every 2nd, after company-paid items)"
    ws["B6"].font = font_label
    ws.merge_cells("B6:E6")
    ws["F6"] = "=EverySwingCost+EverySecondCost/2"
    style_formula(ws["F6"], fmt=AUD, align=right)
    ws["G6"] = "=SwingCostsYear"
    style_formula(ws["G6"], fmt=AUD, align=right)
    ws["H6"] = "Average per swing (every 2nd-swing items counted at half) and the 12-month total, including annual items."
    ws["H6"].font = font_small
    ws.merge_cells("H6:I6")

    headers = [
        "Item", "You pay $", "How often", "Company pays?", "Due month (1=Jan)",
        "Effective $ per swing", "Est. $ in these 12 months", "Notes",
    ]
    for i, h in enumerate(headers, 2):
        ws.cell(9, i, h)
    style_header_row(ws, 9, 2, 9)

    first = 10
    for i, (item, amt, often, company, due, notes, is_ex) in enumerate(EXPENSES):
        r = first + i
        if item:
            ws.cell(r, 2, item)
            style_input(ws.cell(r, 2), example=is_ex)
            ws.cell(r, 3, amt)
            style_input(ws.cell(r, 3), example=is_ex, fmt=AUD)
            ws.cell(r, 4, often)
            style_input(ws.cell(r, 4), example=is_ex)
            ws.cell(r, 5, company)
            style_input(ws.cell(r, 5), example=is_ex)
            if due:
                ws.cell(r, 6, due)
                style_input(ws.cell(r, 6), example=is_ex, fmt=INT)
            else:
                style_input(ws.cell(r, 6), example=False, fmt=INT)
            ws.cell(r, 9, notes)
            style_input(ws.cell(r, 9), example=is_ex)
        else:
            style_input(ws.cell(r, 2), example=False)
            style_input(ws.cell(r, 3), example=False, fmt=AUD)
            style_input(ws.cell(r, 4), example=False)
            ws.cell(r, 4).value = "Every swing"
            style_input(ws.cell(r, 5), example=False)
            ws.cell(r, 5).value = "No"
            style_input(ws.cell(r, 6), example=False, fmt=INT)
            style_input(ws.cell(r, 9), example=False)
        ws.cell(r, 4).alignment = center
        ws.cell(r, 5).alignment = center
        ws.cell(r, 6).alignment = center

        ws.cell(
            r,
            7,
            f'=IF(OR(B{r}="",C{r}=""),0,'
            f'IF(E{r}="Yes",0,'
            f'IF(D{r}="Every swing",N(C{r}),'
            f'IF(D{r}="Every 2nd swing",N(C{r})/2,'
            f'IF(OR(D{r}="Annual",D{r}="One-off"),IF(PayCountWindow=0,0,N(C{r})/PayCountWindow),0)))))',
        )
        style_formula(ws.cell(r, 7), fmt=AUD, align=right)

        ws.cell(
            r,
            8,
            f'=IF(OR(B{r}="",C{r}=""),0,'
            f'IF(E{r}="Yes",0,'
            f'IF(D{r}="Every swing",N(C{r})*PayCountWindow,'
            f'IF(D{r}="Every 2nd swing",N(C{r})*SUMPRODUCT((\'Roster Setup\'!$J$20:$J${19+N_SWINGS}=1)*(MOD(\'Roster Setup\'!$B$20:$B${19+N_SWINGS},2)=1)),'
            f'IF(OR(D{r}="Annual",D{r}="One-off"),N(C{r}),0)))))',
        )
        style_formula(ws.cell(r, 8), fmt=AUD, align=right)
        ws.row_dimensions[r].height = 20

    last = first + N_EXPENSES - 1
    tot = last + 1
    ws.cell(tot, 2, "TOTAL")
    for c in range(2, 7):
        ws.cell(tot, c).fill = fill_navy
        ws.cell(tot, c).protection = locked
        ws.cell(tot, c).font = font_white
    ws.cell(tot, 7, f"=SUM(G{first}:G{last})")
    style_formula(ws.cell(tot, 7), fmt=AUD, align=right)
    ws.cell(tot, 7).font = font_white
    ws.cell(tot, 7).fill = fill_navy
    ws.cell(tot, 8, f"=SUM(H{first}:H{last})")
    style_formula(ws.cell(tot, 8), fmt=AUD, align=right)
    ws.cell(tot, 8).font = font_white
    ws.cell(tot, 8).fill = fill_navy
    ws.cell(tot, 9).fill = fill_navy

    h = tot + 2
    ws[f"B{h}"] = "Every-swing cost (company-paid excluded)"
    ws[f"B{h}"].font = font_small
    ws.merge_cells(f"B{h}:E{h}")
    ws[f"F{h}"] = (
        f'=SUMPRODUCT((D{first}:D{last}="Every swing")*(E{first}:E{last}<>"Yes")*(B{first}:B{last}<>"")*(C{first}:C{last}))'
    )
    style_formula(ws[f"F{h}"], fmt=AUD, align=right)

    ws[f"B{h+1}"] = "Every-2nd-swing cost (company-paid excluded, full amount on those swings)"
    ws[f"B{h+1}"].font = font_small
    ws.merge_cells(f"B{h+1}:E{h+1}")
    ws[f"F{h+1}"] = (
        f'=SUMPRODUCT((D{first}:D{last}="Every 2nd swing")*(E{first}:E{last}<>"Yes")*(B{first}:B{last}<>"")*(C{first}:C{last}))'
    )
    style_formula(ws[f"F{h+1}"], fmt=AUD, align=right)

    ws[f"B{h+2}"] = "Annual + one-off in these 12 months"
    ws[f"B{h+2}"].font = font_small
    ws.merge_cells(f"B{h+2}:E{h+2}")
    ws[f"F{h+2}"] = (
        f'=SUMPRODUCT(((D{first}:D{last}="Annual")+(D{first}:D{last}="One-off"))*(E{first}:E{last}<>"Yes")*(B{first}:B{last}<>"")*(C{first}:C{last}))'
    )
    style_formula(ws[f"F{h+2}"], fmt=AUD, align=right)

    ws.merge_cells(start_row=h + 4, start_column=2, end_row=h + 4, end_column=9)
    ws.cell(
        h + 4,
        2,
        "Every 2nd swing items are applied to odd-numbered swings (1, 3, 5...). Annual and one-off items land in the due month on the Monthly Budget, not on every pay. Flights, parking and travel days are general examples only — your site will differ, and some of these may be claimable (that's a question for a registered tax agent, not this planner).",
    )
    ws.cell(h + 4, 2).font = font_small
    ws.row_dimensions[h + 4].height = 40

    dv_freq = dv_list("Lists!$G$26:$G$29")
    dv_freq.add(f"D{first}:D{last}")
    ws.add_data_validation(dv_freq)
    dv_yn = dv_list("Lists!$G$13:$G$14")
    dv_yn.add(f"E{first}:E{last}")
    ws.add_data_validation(dv_yn)
    dv_mon = dv_list("Lists!$G$32:$G$43")
    dv_mon.add(f"F{first}:F{last}")
    ws.add_data_validation(dv_mon)

    footer_row(ws, h + 6, 2, 9)
    thin_page(ws, "FIFO Swing Planner — Swing Expenses", landscape=True, area=f"$B$1:$I${h+6}")
    protect_sheet(ws)
    return ws, first, last, tot, h, h + 1, h + 2
