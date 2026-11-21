"""Shared colours and openpyxl styles, matched to the Tradie Quote + Invoice Kit."""
from openpyxl.styles import Font, Fill, PatternFill, Border, Side, Alignment, Protection, NamedStyle
from openpyxl.styles.colors import Color
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.formatting.rule import FormulaRule, CellIsRule, ColorScaleRule, DataBarRule
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.page import PageMargins
from openpyxl.comments import Comment
from copy import copy

NAVY = "1F2A44"
NAVY_MID = "4A5672"
ORANGE = "F28C28"
GREEN = "2E7D32"
GREEN_DARK = "1B5E20"
RED = "C62828"
YELLOW = "FFF4CC"
GREY = "F2F3F5"
ORANGE_TINT = "FDE7D3"
ORANGE_TINT2 = "FCE8D6"
LIGHT = "F8F9FA"
WHITE = "FFFFFF"
DARK = "222222"
MUTED = "555555"
LINE = "D0D5DD"
GREEN_BG = "E8F5E9"
RED_BG = "FDECEA"
BLUE_BG = "E8EEF6"
AMBER_BG = "FFF8E1"

thin = Side(style="thin", color=LINE)
med_navy = Side(style="medium", color=NAVY)
thin_navy = Side(style="thin", color=NAVY)
hair = Side(style="hair", color="E0E3E8")

border = Border(left=thin, right=thin, top=thin, bottom=thin)
border_bottom = Border(bottom=thin)
no_border = Border()

unlock = Protection(locked=False)
locked = Protection(locked=True)

fill_navy = PatternFill("solid", fgColor=NAVY)
fill_navy_mid = PatternFill("solid", fgColor=NAVY_MID)
fill_orange = PatternFill("solid", fgColor=ORANGE)
fill_yellow = PatternFill("solid", fgColor=YELLOW)
fill_grey = PatternFill("solid", fgColor=GREY)
fill_example = PatternFill("solid", fgColor=ORANGE_TINT)
fill_light = PatternFill("solid", fgColor=LIGHT)
fill_white = PatternFill("solid", fgColor=WHITE)
fill_green = PatternFill("solid", fgColor=GREEN)
fill_green_bg = PatternFill("solid", fgColor=GREEN_BG)
fill_red_bg = PatternFill("solid", fgColor=RED_BG)
fill_blue_bg = PatternFill("solid", fgColor=BLUE_BG)
fill_amber = PatternFill("solid", fgColor=AMBER_BG)
fill_orange_soft = PatternFill("solid", fgColor="FDE7D3")

font_title = Font(name="Arial", size=18, bold=True, color=NAVY)
font_title_white = Font(name="Arial", size=16, bold=True, color=WHITE)
font_section = Font(name="Arial", size=11, bold=True, color=WHITE)
font_section_navy = Font(name="Arial", size=11, bold=True, color=NAVY)
font_label = Font(name="Arial", size=10, bold=True, color=DARK)
font_body = Font(name="Arial", size=10, color=DARK)
font_small = Font(name="Arial", size=9, color=MUTED)
font_small_dark = Font(name="Arial", size=9, color=DARK)
font_muted = Font(name="Arial", size=10, italic=True, color=MUTED)
font_input = Font(name="Arial", size=10, color=DARK)
font_formula = Font(name="Arial", size=10, color="333333")
font_orange = Font(name="Arial", size=11, bold=True, color=ORANGE)
font_orange_sm = Font(name="Arial", size=9, bold=True, color=ORANGE)
font_white = Font(name="Arial", size=10, bold=True, color=WHITE)
font_white_lg = Font(name="Arial", size=14, bold=True, color=WHITE)
font_kpi = Font(name="Arial", size=14, bold=True, color=NAVY)
font_kpi_sm = Font(name="Arial", size=9, bold=True, color=MUTED)
font_warn = Font(name="Arial", size=10, bold=True, color=RED)
font_ok = Font(name="Arial", size=10, bold=True, color=GREEN_DARK)
font_header = Font(name="Arial", size=9, bold=True, color=WHITE)
font_footer = Font(name="Arial", size=8, italic=True, color=MUTED)
font_num = Font(name="Arial", size=10, color=DARK)
font_banner = Font(name="Arial", size=10, bold=True, color="8A4B08")

center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left = Alignment(horizontal="left", vertical="center", wrap_text=True)
left_top = Alignment(horizontal="left", vertical="top", wrap_text=True)
right = Alignment(horizontal="right", vertical="center")

AUD = '"$"#,##0.00'
AUD0 = '"$"#,##0'
PCT = '0%'
PCT1 = '0.0%'
DATE = "DD/MM/YYYY"
MONTH = "MMM YYYY"
INT = "0"
NUM = "#,##0.00"
NUM1 = "0.0"

FOOTER = "General info only — not financial, tax or legal advice. You're responsible for your own budget. moneysmart.gov.au"


def apply_header_bar(ws, row, start_col, end_col, title, fill=fill_navy, font=font_title_white, height=28):
    ws.merge_cells(start_row=row, start_column=start_col, end_row=row, end_column=end_col)
    cell = ws.cell(row, start_col, title)
    cell.font = font
    cell.fill = fill
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for c in range(start_col, end_col + 1):
        ws.cell(row, c).fill = fill
        ws.cell(row, c).protection = locked
    ws.row_dimensions[row].height = height
    return cell


def section_bar(ws, row, start_col, end_col, title):
    ws.merge_cells(start_row=row, start_column=start_col, end_row=row, end_column=end_col)
    cell = ws.cell(row, start_col, title)
    cell.font = font_section
    cell.fill = fill_navy
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for c in range(start_col, end_col + 1):
        ws.cell(row, c).fill = fill_navy
        ws.cell(row, c).protection = locked
    ws.row_dimensions[row].height = 20
    return cell


def style_input(cell, example=False, fmt=None):
    cell.fill = fill_example if example else fill_yellow
    cell.font = font_input
    cell.alignment = left
    cell.protection = unlock
    cell.border = border
    if fmt:
        cell.number_format = fmt


def style_formula(cell, fmt=None, align=None):
    cell.fill = fill_grey
    cell.font = font_formula
    cell.alignment = align or left
    cell.protection = locked
    cell.border = border
    if fmt:
        cell.number_format = fmt


def style_label(cell, text=None):
    if text is not None:
        cell.value = text
    cell.font = font_label
    cell.alignment = left
    cell.protection = locked


def style_header_row(ws, row, start_col, end_col):
    for c in range(start_col, end_col + 1):
        cell = ws.cell(row, c)
        cell.font = font_header
        cell.fill = fill_navy
        cell.alignment = center
        cell.protection = locked
        cell.border = border
    ws.row_dimensions[row].height = 24


def set_col_widths(ws, widths, start=1):
    for i, w in enumerate(widths, start=start):
        ws.column_dimensions[get_column_letter(i)].width = w


def thin_page(ws, title, landscape=False, fit_width=1, fit_height=1, area=None):
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = fit_width
    ws.page_setup.fitToHeight = fit_height
    ws.page_setup.horizontalCentered = True
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.6, bottom=0.6, header=0.25, footer=0.25)
    ws.oddHeader.left.text = title
    ws.oddHeader.left.font = "Arial"
    ws.oddHeader.left.size = 8
    ws.oddFooter.left.text = FOOTER
    ws.oddFooter.left.font = "Arial"
    ws.oddFooter.left.size = 7
    ws.oddFooter.right.text = "Page &P of &N"
    ws.oddFooter.right.font = "Arial"
    ws.oddFooter.right.size = 7
    if area:
        ws.print_area = area
    ws.sheet_view.showGridLines = False
    ws.sheet_view.showRowColHeaders = True
    ws.sheet_view.zoomScale = 110
    ws.sheet_view.view = "normal"
    ws.sheet_properties.outlinePr.summaryBelow = True


def footer_row(ws, row, start_col, end_col, text=None):
    ws.merge_cells(start_row=row, start_column=start_col, end_row=row, end_column=end_col)
    cell = ws.cell(row, start_col, text or FOOTER)
    cell.font = font_footer
    cell.alignment = left
    cell.protection = locked
    return cell


def add_name(wb, name, ref):
    # Replace if already present
    try:
        if name in wb.defined_names:
            del wb.defined_names[name]
    except Exception:
        pass
    wb.defined_names.add(DefinedName(name, attr_text=ref))


def dv_list(formula, allow_blank=True):
    dv = DataValidation(
        type="list",
        formula1=formula,
        allow_blank=allow_blank,
        showDropDown=False,
        showErrorMessage=True,
        errorTitle="Pick from the list",
        error="Please pick a value from the dropdown.",
        promptTitle="Choose",
        prompt="Pick from the list.",
        showInputMessage=True,
    )
    return dv


def protect_sheet(ws):
    ws.protection.sheet = True
    ws.protection.enable()
    ws.protection.selectLockedCells = True
    ws.protection.selectUnlockedCells = True
    ws.protection.formatCells = True
    ws.protection.formatColumns = True
    ws.protection.formatRows = True
    ws.protection.insertColumns = False
    ws.protection.insertRows = False
    ws.protection.deleteColumns = False
    ws.protection.deleteRows = False
    ws.protection.sort = True
    ws.protection.autoFilter = True
