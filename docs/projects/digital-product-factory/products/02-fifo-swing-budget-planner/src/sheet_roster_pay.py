"""Roster Setup and Pay per swing tabs."""
from openpyxl.styles import Font, PatternFill, Alignment, Protection
from openpyxl.formatting.rule import FormulaRule
from styles import *
from constants import *


def write_roster(wb):
    ws = wb.create_sheet("Roster Setup", 1)
    ws.sheet_properties.tabColor = NAVY
    set_col_widths(ws, [2.2, 28, 22, 14, 14, 14, 14, 14, 20, 18, 16, 22, 20])
    apply_header_bar(ws, 1, 2, 13, "Roster Setup", height=28)
    ws.merge_cells("B2:M2")
    ws["B2"] = "Set your swing pattern once. The planner builds 12 months of on-swing, R&R and pay dates from your first swing day."
    ws["B2"].font = Font(name="Arial", size=10, color=MUTED)
    ws.merge_cells("B3:M3")
    ws["B3"] = "EXAMPLE DATA in orange — type over it. This example is a 2 weeks on / 1 week off roster starting Monday 2 November 2026."
    ws["B3"].font = font_banner
    ws["B3"].fill = fill_example
    for c in range(2, 14):
        ws.cell(3, c).fill = fill_example
    ws.row_dimensions[3].height = 20

    section_bar(ws, 5, 2, 5, "YOUR ROSTER")
    labels = [
        (6, "Name / household"),
        (7, "Roster type"),
        (8, "Days on"),
        (9, "Days off"),
        (10, "Custom days on"),
        (11, "Custom days off"),
        (12, "First day on swing"),
        (13, "Pay lands this many days after the last day on swing"),
        (14, "Planning window (12 months)"),
    ]
    for r, lab in labels:
        ws.cell(r, 2, lab).font = font_label
        ws.cell(r, 2).alignment = left
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)

    ws["C6"] = EXAMPLE_NAME
    style_input(ws["C6"], example=True)
    ws["D6"] = "Just a label, so you and whoever manages the home bills know whose file this is."
    ws["D6"].font = font_small

    ws["C7"] = EXAMPLE_ROSTER
    style_input(ws["C7"], example=True)
    ws["D7"] = "Pick Custom to type your own days on and off below."
    ws["D7"].font = font_small

    ws["C8"] = '=IF(C7="","",IF(C7="Custom",IF(C10="",0,C10),IFERROR(INDEX(Lists!$C$4:$C$13,MATCH(C7,Lists!$B$4:$B$13,0)),0)))'
    style_formula(ws["C8"], fmt=INT, align=center)
    ws["D8"] = "Filled in from the roster type. For Custom, this uses the box below."
    ws["D8"].font = font_small

    ws["C9"] = '=IF(C7="","",IF(C7="Custom",IF(C11="",0,C11),IFERROR(INDEX(Lists!$D$4:$D$13,MATCH(C7,Lists!$B$4:$B$13,0)),0)))'
    style_formula(ws["C9"], fmt=INT, align=center)

    ws["C10"] = 14
    style_input(ws["C10"], example=True, fmt=INT)
    ws["C10"].alignment = center
    ws["D10"] = "Only used when Roster type is Custom."
    ws["D10"].font = font_small

    ws["C11"] = 7
    style_input(ws["C11"], example=True, fmt=INT)
    ws["C11"].alignment = center

    ws["C12"] = EXAMPLE_START
    style_input(ws["C12"], example=True, fmt=DATE)
    ws["C12"].alignment = center
    ws["D12"] = "The first day you are on site for a swing. Use a recent or upcoming one."
    ws["D12"].font = font_small

    ws["C13"] = EXAMPLE_PAY_LAG
    style_input(ws["C13"], example=True, fmt=INT)
    ws["C13"].alignment = center
    ws["D13"] = "E.g. 3 means if the swing ends on a Sunday, pay is dated the Wednesday. Check a payslip."
    ws["D13"].font = font_small

    ws["C14"] = '=IF(C12="","",TEXT(DATE(YEAR(C12),MONTH(C12),1),"DD/MM/YYYY")&"  to  "&TEXT(EDATE(DATE(YEAR(C12),MONTH(C12),1),12)-1,"DD/MM/YYYY"))'
    style_formula(ws["C14"])
    ws.merge_cells("C14:E14")

    ws["G6"] = "Budget start (1st of month)"
    ws["G6"].font = font_small
    ws["H6"] = '=IF(C12="","",DATE(YEAR(C12),MONTH(C12),1))'
    style_formula(ws["H6"], fmt=DATE, align=center)

    ws["G7"] = "Budget end (last day of month 12)"
    ws["G7"].font = font_small
    ws["H7"] = '=IF(H6="","",EDATE(H6,12)-1)'
    style_formula(ws["H7"], fmt=DATE, align=center)

    ws["G8"] = "Cycle length (days)"
    ws["G8"].font = font_small
    ws["H8"] = '=IF(OR(C8="",C9=""),"",C8+C9)'
    style_formula(ws["H8"], fmt=INT, align=center)

    ws["G9"] = "Swings starting in the window"
    ws["G9"].font = font_small
    ws["H9"] = f'=COUNTIF(C20:C{19+N_SWINGS},">0")'
    style_formula(ws["H9"], fmt=INT, align=center)

    ws["G10"] = "Pays landing in these 12 months"
    ws["G10"].font = font_small
    ws["H10"] = f'=COUNTIF(J20:J{19+N_SWINGS},1)'
    style_formula(ws["H10"], fmt=INT, align=center)

    ws["G11"] = "Next pay date"
    ws["G11"].font = font_small
    # MATCH on TRUE with INDEX wrapper — works in Excel; LibreOffice may need a different approach.
    # Safer: use a helper or AGGREGATE. MIN of dates >= TODAY is simpler:
    # =MIN(IF(...)) is array. Use:
    # I will use SUMPRODUCT/MIN with a construct that works:
    # =IFERROR(1/(1/MIN(IF((G20:Gxx>=TODAY())*(G20:Gxx<>""),G20:Gxx))),"")
    # That's an array formula.
    # Alternative non-array: LOOKUP
    # =LOOKUP(2,1/((G20:G71>=TODAY())*(G20:G71<>"")),G20:G71) gives LAST not first.
    # For first date >= TODAY, a common non-array trick is not portable.
    # I'll use a helper column N later, or just:
    # Excel 365 / Sheets: MINIFS(G20:G71,G20:G71,">="&TODAY())
    # MINIFS is in Excel 2019+, Sheets, and LibreOffice 5.2+? LibreOffice has MINIFS since 5.2. Good enough. Kit said Excel 2016...
    # Excel 2016 doesn't have MINIFS. AGGREGATE(5,6,...) no.
    # I'll add a helper column N "NextPayFlag" or compute next pay in a helper that's a running formula.
    # Helper col N: if pay date >= TODAY and start not blank, pay date, else "". Then MIN of that column. But MIN of blanks... MIN ignores text, ignores True? MIN of dates and blanks works if blanks are "".
    # =MIN(N20:N71) if they're dates or "". MIN of empty is 0. Use:
    # =IF(COUNT(N20:N71)=0,"",MIN(N20:N71))
    ws["H11"] = f'=IF(COUNT(N20:N{19+N_SWINGS})=0,"",MIN(N20:N{19+N_SWINGS}))'
    style_formula(ws["H11"], fmt=DATE, align=center)

    ws["G12"] = "Next pay amount"
    ws["G12"].font = font_small
    ws["H12"] = f'=IF(H11="","",IFERROR(INDEX(H20:H{19+N_SWINGS},MATCH(H11,G20:G{19+N_SWINGS},0)),""))'
    style_formula(ws["H12"], fmt=AUD, align=right)

    ws["G13"] = "Today's status"
    ws["G13"].font = font_small
    # Use helper similarly? LOOKUP last status where start<=today<=RR end
    # I'll do a helper column O for "is current cycle"
    ws["H13"] = f'=IFERROR(INDEX(K20:K{19+N_SWINGS},MATCH("Y",O20:O{19+N_SWINGS},0)),"Off roster / outside this window")'
    style_formula(ws["H13"], align=center)

    ws.merge_cells("G14:M14")
    ws["G14"] = "A swing still lists if it starts inside the 12-month window, even if the pay date falls just after. The monthly budget only counts pays that land inside the window."
    ws["G14"].font = font_small

    section_bar(ws, 16, 2, 13, "12 MONTHS OF SWINGS")
    ws.merge_cells("B17:M17")
    ws["B17"] = "Pay override: leave it blank to use the standard planning pay from the Pay per swing tab. Type a figure only when that swing was actually different. Grey columns are calculated."
    ws["B17"].font = font_small
    ws.row_dimensions[17].height = 20

    headers = [
        (2, "Swing #"),
        (3, "On-swing start"),
        (4, "On-swing end"),
        (5, "R&R start"),
        (6, "R&R end"),
        (7, "Pay date"),
        (8, "Pay amount"),
        (9, "Pay override (optional)"),
        (10, "In 12-month budget?"),
        (11, "Status"),
        (12, "Notes"),
        (13, "Swing costs on this pay"),
    ]
    for c, h in headers:
        ws.cell(19, c, h)
    style_header_row(ws, 19, 2, 13)

    first = 20
    last = 19 + N_SWINGS
    for i in range(N_SWINGS):
        r = first + i
        n = i + 1
        ws.cell(r, 2, f'=IF(C{r}="","",{n})')
        style_formula(ws.cell(r, 2), fmt=INT, align=center)

        if i == 0:
            ws.cell(r, 3, '=IF(C12="","",C12)')
        else:
            prev = r - 1
            ws.cell(r, 3, f'=IF(OR(C{prev}="",F{prev}="",C8="",C9=""),"",IF(F{prev}+1>$H$7,"",F{prev}+1))')
        style_formula(ws.cell(r, 3), fmt=DATE, align=center)

        ws.cell(r, 4, f'=IF(C{r}="","",C{r}+$C$8-1)')
        style_formula(ws.cell(r, 4), fmt=DATE, align=center)
        ws.cell(r, 5, f'=IF(C{r}="","",D{r}+1)')
        style_formula(ws.cell(r, 5), fmt=DATE, align=center)
        ws.cell(r, 6, f'=IF(C{r}="","",D{r}+$C$9)')
        style_formula(ws.cell(r, 6), fmt=DATE, align=center)
        ws.cell(r, 7, f'=IF(C{r}="","",D{r}+$C$13)')
        style_formula(ws.cell(r, 7), fmt=DATE, align=center)

        ws.cell(r, 8, f'=IF(C{r}="","",IF(I{r}="",IF(PlanningPay="",0,PlanningPay),I{r}))')
        style_formula(ws.cell(r, 8), fmt=AUD, align=right)

        style_input(ws.cell(r, 9), example=False, fmt=AUD)
        ws.cell(r, 9).value = None

        ws.cell(r, 10, f'=IF(G{r}="","",IF(AND(G{r}>=$H$6,G{r}<=$H$7),1,0))')
        style_formula(ws.cell(r, 10), align=center)
        ws.cell(r, 10).number_format = '[=1]"Yes";[=0]"No"'

        ws.cell(r, 11, f'=IF(C{r}="","",IF(TODAY()<C{r},"Upcoming",IF(TODAY()<=D{r},"On swing",IF(TODAY()<=F{r},"R&R","Done"))))')
        style_formula(ws.cell(r, 11), align=center)

        style_input(ws.cell(r, 12), example=False)
        ws.cell(r, 12).value = None

        # Swing costs: every-swing + every 2nd on odd swings, only if in window
        ws.cell(r, 13, f'=IF(OR(C{r}="",N(J{r})<>1),"",EverySwingCost+IF(MOD(B{r},2)=1,EverySecondCost,0))')
        style_formula(ws.cell(r, 13), fmt=AUD, align=right)

        # Helper N: future pay dates (for next pay MIN)
        ws.cell(r, 14, f'=IF(OR(G{r}="",G{r}<TODAY()),"",G{r})')
        style_formula(ws.cell(r, 14), fmt=DATE)
        # Helper O: is today inside this cycle
        ws.cell(r, 15, f'=IF(OR(C{r}="",TODAY()<C{r},TODAY()>F{r}),"","Y")')
        style_formula(ws.cell(r, 15))
        ws.row_dimensions[r].height = 18

    # Hide helper columns N and O
    ws.column_dimensions["N"].hidden = True
    ws.column_dimensions["O"].hidden = True

    green = PatternFill("solid", fgColor=GREEN_BG)
    amber = PatternFill("solid", fgColor=AMBER_BG)
    blue = PatternFill("solid", fgColor=BLUE_BG)
    greyf = PatternFill("solid", fgColor="EEEEEE")
    ws.conditional_formatting.add(
        f"K{first}:K{last}",
        FormulaRule(formula=[f'K{first}="On swing"'], fill=green, font=Font(name="Arial", size=10, bold=True, color=GREEN_DARK)),
    )
    ws.conditional_formatting.add(
        f"K{first}:K{last}",
        FormulaRule(formula=[f'K{first}="R&R"'], fill=amber, font=Font(name="Arial", size=10, bold=True, color="8A4B08")),
    )
    ws.conditional_formatting.add(
        f"K{first}:K{last}",
        FormulaRule(formula=[f'K{first}="Upcoming"'], fill=blue),
    )
    ws.conditional_formatting.add(
        f"K{first}:K{last}",
        FormulaRule(formula=[f'K{first}="Done"'], fill=greyf, font=Font(name="Arial", size=10, color=MUTED)),
    )

    dv_roster = dv_list("Lists!$B$4:$B$13")
    dv_roster.add("C7")
    ws.add_data_validation(dv_roster)

    footer_row(ws, last + 2, 2, 13)
    ws.freeze_panes = "C20"
    ws.auto_filter.ref = f"B19:M{last}"
    thin_page(ws, "FIFO Swing Planner — Roster Setup", landscape=True, fit_height=0, area=f"$B$1:$M${last+2}")
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = "1:19"
    protect_sheet(ws)
    return ws


def write_pay(wb):
    ws = wb.create_sheet("Pay per swing", 2)
    ws.sheet_properties.tabColor = ORANGE
    set_col_widths(ws, [2.2, 52, 22, 55])
    apply_header_bar(ws, 1, 2, 4, "Pay per swing")
    ws.merge_cells("B2:D2")
    ws["B2"] = "Tell the planner what each swing is worth. The safest figure is your actual take-home (net) from a payslip. The hourly estimate is a rough guide only — not a tax calculation and not financial advice."
    ws["B2"].font = Font(name="Arial", size=10, color=MUTED)
    ws["B2"].alignment = left
    ws.row_dimensions[2].height = 32
    ws.merge_cells("B3:D3")
    ws["B3"] = "EXAMPLE DATA in orange — type over it. This example uses a take-home of $6,750 per swing (a 2/1 swing)."
    ws["B3"].font = font_banner
    ws["B3"].fill = fill_example
    for c in range(2, 5):
        ws.cell(3, c).fill = fill_example

    section_bar(ws, 5, 2, 4, "HOW DO YOU WANT TO ENTER PAY?")
    ws["B6"] = "Method"
    ws["B6"].font = font_label
    ws["C6"] = "Enter my take-home (net) per swing"
    style_input(ws["C6"], example=True)
    ws.merge_cells("C6:D6")

    section_bar(ws, 8, 2, 4, "A. YOUR PAYSLIP FIGURES  (used when you pick a take-home or gross method)")
    ws["B9"] = "Take-home (net) per swing"
    ws["B9"].font = font_label
    ws["C9"] = EXAMPLE_NET
    style_input(ws["C9"], example=True, fmt=AUD)
    ws["D9"] = "What actually hits your account each swing. Use this if you can."
    ws["D9"].font = font_small

    ws["B10"] = "Gross per swing (optional)"
    ws["B10"].font = font_label
    ws["C10"] = EXAMPLE_GROSS
    style_input(ws["C10"], example=True, fmt=AUD)
    ws["D10"] = "Only needed if you picked 'Enter my gross per swing'."
    ws["D10"].font = font_small

    ws["B11"] = "If using gross: deductions as $ or %?"
    ws["B11"].font = font_label
    ws["C11"] = "$"
    style_input(ws["C11"], example=True)
    ws["C11"].alignment = center
    ws["D11"] = "Your own figure — the planner does not work out tax."
    ws["D11"].font = font_small

    ws["B12"] = "Estimated deductions ($ or %, matching the box above)"
    ws["B12"].font = font_label
    ws["C12"] = EXAMPLE_DEDUCT
    style_input(ws["C12"], example=True, fmt=AUD)
    ws["D12"] = "If you picked %, type 28 for 28% (or 0.28). This is not a tax calculation."
    ws["D12"].font = font_small

    ws["B13"] = "Net from gross (for reference)"
    ws["B13"].font = font_label
    ws["C13"] = '=IF(C10="","",IF(C11="%",C10*(1-IF(C12>1,C12/100,C12)),C10-N(C12)))'
    style_formula(ws["C13"], fmt=AUD, align=right)
    ws["D13"] = "Gross minus the deduction figure you typed. Not tax advice."
    ws["D13"].font = font_small

    section_bar(ws, 15, 2, 4, "B. OPTIONAL HOURLY ESTIMATE  — rough guide only, not tax advice")
    ws.merge_cells("B16:D16")
    ws["B16"] = "Use this only if you don't have a payslip yet (e.g. a new roster or a role change). It multiplies hours by a rate and takes off a deduction figure you type. It does not apply tax scales, super, HECS, penalties or FIFO allowances the way payroll would."
    ws["B16"].font = font_small
    ws["B16"].alignment = left
    ws.row_dimensions[16].height = 36

    ws["B17"] = "Ordinary hourly rate"
    ws["B17"].font = font_label
    ws["C17"] = EXAMPLE_HOURLY
    style_input(ws["C17"], example=True, fmt=AUD)
    ws["D17"] = "Your ordinary rate, not the loaded FIFO package."
    ws["D17"].font = font_small

    ws["B18"] = "Hours per day (ordinary)"
    ws["B18"].font = font_label
    ws["C18"] = EXAMPLE_HPD
    style_input(ws["C18"], example=True, fmt=NUM1)
    ws["C18"].alignment = center

    ws["B19"] = "Use roster days on?"
    ws["B19"].font = font_label
    ws["C19"] = "Yes"
    style_input(ws["C19"], example=True)
    ws["C19"].alignment = center
    ws["D19"] = "Yes = hours per day x days on from Roster Setup."
    ws["D19"].font = font_small

    ws["B20"] = "Or override total ordinary hours this swing"
    ws["B20"].font = font_label
    style_input(ws["C20"], example=False, fmt=NUM1)
    ws["C20"].value = None
    ws["D20"] = "Leave blank to use hours per day x days on (when Yes above)."
    ws["D20"].font = font_small

    ws["B21"] = "Overtime hours this swing (optional)"
    ws["B21"].font = font_label
    ws["C21"] = 0
    style_input(ws["C21"], example=True, fmt=NUM1)
    ws["C21"].alignment = center

    ws["B22"] = "Overtime hourly rate (optional)"
    ws["B22"].font = font_label
    style_input(ws["C22"], example=False, fmt=AUD)
    ws["C22"].value = None
    ws["D22"] = "Leave blank to use 1.5 x your ordinary rate. That's a common rule of thumb, not your award."
    ws["D22"].font = font_small

    ws["B23"] = "Allowances per swing (site, travel, etc.)"
    ws["B23"].font = font_label
    ws["C23"] = EXAMPLE_ALLOW
    style_input(ws["C23"], example=True, fmt=AUD)
    ws["D23"] = "Add the allowances that usually show on the swing, if you know them."
    ws["D23"].font = font_small

    ws["B24"] = "Estimated deductions on this estimate ($ or %?)"
    ws["B24"].font = font_label
    ws["C24"] = "$"
    style_input(ws["C24"], example=True)
    ws["C24"].alignment = center

    ws["B25"] = "Estimated tax and other deductions (your figure)"
    ws["B25"].font = font_label
    ws["C25"] = EXAMPLE_DEDUCT
    style_input(ws["C25"], example=True, fmt=AUD)
    ws["D25"] = "Type your own allowance for tax and other deductions. The planner will not work this out for you."
    ws["D25"].font = font_small

    ws["B27"] = "Ordinary hours used"
    ws["B27"].font = font_label
    ws["C27"] = '=IF(C20<>"",C20,IF(AND(C19="Yes",C18<>"",DaysOn<>""),C18*DaysOn,C18))'
    style_formula(ws["C27"], fmt=NUM1, align=center)

    ws["B28"] = "OT rate used"
    ws["B28"].font = font_label
    ws["C28"] = '=IF(C22="",IF(C17="","",C17*1.5),C22)'
    style_formula(ws["C28"], fmt=AUD, align=right)

    ws["B29"] = "Gross estimate (rough guide only)"
    ws["B29"].font = font_label
    ws["C29"] = '=IF(C17="","",N(C17)*N(C27)+N(C21)*N(C28)+N(C23))'
    style_formula(ws["C29"], fmt=AUD, align=right)
    ws["D29"] = "Ordinary + overtime + allowances. Not a payslip."
    ws["D29"].font = font_small

    ws["B30"] = "Estimated net (rough guide only)"
    ws["B30"].font = font_label
    ws["C30"] = '=IF(C29="","",IF(C24="%",C29*(1-IF(C25>1,C25/100,C25)),C29-N(C25)))'
    style_formula(ws["C30"], fmt=AUD, align=right)
    ws["D30"] = "Gross estimate minus the deduction figure you typed. Not tax advice."
    ws["D30"].font = font_small

    section_bar(ws, 32, 2, 4, "PAY USED FOR PLANNING")
    ws["B33"] = "The rest of this planner uses this figure"
    ws["B33"].font = font_label
    ws["C33"] = (
        '=IF(C6="Enter my take-home (net) per swing",N(C9),'
        'IF(C6="Enter my gross per swing",N(C13),'
        'IF(C6="Estimate from hourly rate (rough guide only)",N(C30),N(C9))))'
    )
    style_formula(ws["C33"], fmt=AUD, align=right)
    ws["C33"].font = font_kpi
    ws["C33"].fill = fill_green_bg
    ws.row_dimensions[33].height = 26

    ws.merge_cells("B34:D34")
    ws["B34"] = (
        "If you picked the hourly estimate, treat this as a rough guide only — not a tax calculation and not financial advice. "
        "When you have a payslip, switch the method to take-home and type what actually landed. "
        "To vary one swing, use the Pay override column on Roster Setup rather than changing this figure."
    )
    ws["B34"].font = font_small
    ws["B34"].alignment = left
    ws.row_dimensions[34].height = 48

    dv_method = dv_list("Lists!$G$4:$G$6")
    dv_method.add("C6")
    ws.add_data_validation(dv_method)
    dv_ds = dv_list("Lists!$G$9:$G$10")
    dv_ds.add("C11")
    dv_ds.add("C24")
    ws.add_data_validation(dv_ds)
    dv_yn = dv_list("Lists!$G$13:$G$14")
    dv_yn.add("C19")
    ws.add_data_validation(dv_yn)

    footer_row(ws, 36, 2, 4)
    thin_page(ws, "FIFO Swing Planner — Pay per swing", area="$B$1:$D$36")
    protect_sheet(ws)
    return ws
