#!/usr/bin/env python3
"""Quick Start + bonus checklist PDFs, styled like the Tradie kit."""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    ListFlowable, ListItem, KeepTogether, HRFlowable, Flowable,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Liberation Sans is the Arial stand-in already on the box
pdfmetrics.registerFont(TTFont("LSans", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("LSans-Bold", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("LSans-Italic", "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"))
pdfmetrics.registerFont(TTFont("LSans-BoldItalic", "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("LSans", normal="LSans", bold="LSans-Bold", italic="LSans-Italic", boldItalic="LSans-BoldItalic")

NAVY = HexColor("#1F2A44")
ORANGE = HexColor("#F28C28")
GREEN = HexColor("#2E7D32")
MUTED = HexColor("#555555")
DARK = HexColor("#222222")
LINE = HexColor("#D0D5DD")
LIGHT = HexColor("#F8F9FA")
YELLOW = HexColor("#FFF4CC")
EXAMPLE = HexColor("#FDE7D3")
GREY = HexColor("#F2F3F5")
GREEN_BG = HexColor("#E8F5E9")

FOOTER_QSG = "FIFO Swing Pay-Split & Budget Planner — Quick Start  |  General info only — not financial, tax or legal advice."
FOOTER_BONUS = "Bonus — FIFO Money Checklist: first 90 days on swing  |  General info only — not financial, tax or legal advice."


class HBar(Flowable):
    def __init__(self, text, width, height=18):
        super().__init__()
        self.text = text
        self.width = width
        self.height = height

    def draw(self):
        self.canv.setFillColor(NAVY)
        self.canv.roundRect(0, 0, self.width, self.height, 1, fill=1, stroke=0)
        self.canv.setFillColor(white)
        self.canv.setFont("LSans-Bold", 9)
        self.canv.drawString(6, 5, self.text)


def styles():
    ss = getSampleStyleSheet()
    ss.add(ParagraphStyle("TitleNavy", fontName="LSans-Bold", fontSize=16, leading=20, textColor=NAVY, spaceAfter=4))
    ss.add(ParagraphStyle("Sub", fontName="LSans", fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=8))
    ss.add(ParagraphStyle("Body", fontName="LSans", fontSize=9, leading=12.5, textColor=DARK, spaceAfter=4))
    ss.add(ParagraphStyle("BodySm", fontName="LSans", fontSize=8.5, leading=11.5, textColor=DARK, spaceAfter=3))
    ss.add(ParagraphStyle("Small", fontName="LSans", fontSize=8, leading=11, textColor=MUTED, spaceAfter=3))
    ss.add(ParagraphStyle("Label", fontName="LSans-Bold", fontSize=9, leading=12, textColor=DARK))
    ss.add(ParagraphStyle("OrangeNum", fontName="LSans-Bold", fontSize=10, leading=13, textColor=ORANGE, alignment=TA_CENTER))
    ss.add(ParagraphStyle("Th", fontName="LSans-Bold", fontSize=8, leading=10, textColor=white))
    ss.add(ParagraphStyle("Td", fontName="LSans", fontSize=8, leading=11, textColor=DARK))
    ss.add(ParagraphStyle("Banner", fontName="LSans-Bold", fontSize=8.5, leading=11, textColor=HexColor("#8A4B08"), spaceAfter=6))
    ss.add(ParagraphStyle("Check", fontName="LSans", fontSize=9, leading=12.5, textColor=DARK, leftIndent=14, spaceAfter=2))
    ss.add(ParagraphStyle("H2", fontName="LSans-Bold", fontSize=11, leading=14, textColor=NAVY, spaceBefore=6, spaceAfter=4))
    ss.add(ParagraphStyle("Fine", fontName="LSans-Italic", fontSize=8, leading=11, textColor=MUTED, spaceBefore=4))
    return ss


def _footer(canvas, doc, text):
    canvas.saveState()
    canvas.setFillColor(ORANGE)
    canvas.rect(0, A4[1] - 6, A4[0], 6, fill=1, stroke=0)
    canvas.setFillColor(MUTED)
    canvas.setFont("LSans", 7)
    canvas.drawString(16 * mm, 10 * mm, text)
    canvas.drawRightString(A4[0] - 16 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _table(data, col_widths, header=True):
    t = Table(data, colWidths=col_widths, hAlign="LEFT")
    cmds = [
        ("FONTNAME", (0, 0), (-1, 0), "LSans-Bold") if header else ("FONTNAME", (0, 0), (-1, -1), "LSans"),
        ("FONTNAME", (0, 1), (-1, -1), "LSans"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (-1, 0), white) if header else ("TEXTCOLOR", (0, 0), (-1, -1), DARK),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY) if header else ("BACKGROUND", (0, 0), (-1, -1), white),
        ("TEXTCOLOR", (0, 1), (-1, -1), DARK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("GRID", (0, 0), (-1, -1), 0.3, LINE),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
    ]
    t.setStyle(TableStyle(cmds))
    return t


def _steps(items, s, usable):
    rows = []
    for num, text in items:
        rows.append([
            Paragraph(str(num), s["OrangeNum"]),
            Paragraph(text, s["Body"]),
        ])
    t = Table(rows, colWidths=[10 * mm, usable - 10 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


def build_quick_start(path: Path):
    s = styles()
    usable = A4[0] - 32 * mm
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=14 * mm, bottomMargin=16 * mm,
        title="FIFO Swing Pay-Split & Budget Planner — Quick Start",
        author="Digital Product Factory",
        subject="General info only — not financial, tax or legal advice",
    )
    story = []
    story.append(Paragraph("Quick Start Guide", s["TitleNavy"]))
    story.append(Paragraph(
        "FIFO Swing Pay-Split &amp; Budget Planner — from download to a working 12-month plan in about 15 minutes.",
        s["Sub"],
    ))

    story.append(HBar("WHAT'S IN THE BOX", usable))
    story.append(Spacer(1, 4))
    box = [
        ["1", Paragraph("<b>Aussie-FIFO-Swing-Budget-Planner.xlsx</b> — the workbook. Works in Excel (Windows/Mac) and Google Sheets. No macros.", s["Td"])],
        ["2", Paragraph("This Quick Start Guide.", s["Td"])],
        ["3", Paragraph("<b>Bonus: FIFO Money Checklist — first 90 days on swing</b> — a plain list so the first few pays don't get away from you.", s["Td"])],
    ]
    t = Table(box, colWidths=[10 * mm, usable - 10 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "LSans-Bold"),
        ("FONTSIZE", (0, 0), (0, -1), 10),
        ("TEXTCOLOR", (0, 0), (0, -1), ORANGE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

    story.append(HBar("THE TABS, IN PLAIN ENGLISH", usable))
    story.append(Spacer(1, 4))
    tabs = [
        [Paragraph("<b>Quick Start</b>", s["Td"]), Paragraph("How to use it, colour key, Google Sheets tips, and a live snapshot once the other tabs have numbers.", s["Td"])],
        [Paragraph("<b>Roster Setup</b>", s["Td"]), Paragraph("Pick your roster (2/1, 8/6, 7/7, 14/14 or Custom) and the first day of a swing. The sheet builds 12 months of on-swing, R&amp;R and pay dates.", s["Td"])],
        [Paragraph("<b>Pay per swing</b>", s["Td"]), Paragraph("Enter your take-home (best), your gross, or a rough hourly estimate. The estimate is a guide only — not a tax calculation.", s["Td"])],
        [Paragraph("<b>Pay-Split</b>", s["Td"]), Paragraph("Give each pay a job: bills, home/family, savings, offset, fun, and a buffer for the swing off. The sheet checks it adds to 100%.", s["Td"])],
        [Paragraph("<b>Monthly Budget</b>", s["Td"]), Paragraph("Income from the swings that land in each month, against home bills and swing costs. Shows the surplus or shortfall — FIFO pay is lumpy.", s["Td"])],
        [Paragraph("<b>Savings Goals</b>", s["Td"]), Paragraph("Optional targets, what you've already got, and how much you'll put in each swing. The dates are just maths, not a promise.", s["Td"])],
        [Paragraph("<b>Swing Expenses</b>", s["Td"]), Paragraph("Flights (if you pay them), airport parking, travel-day food, camp extras. Tick Yes if the company pays it.", s["Td"])],
    ]
    tt = Table(tabs, colWidths=[38 * mm, usable - 38 * mm], hAlign="LEFT")
    tt.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
        ("BACKGROUND", (0, 2), (-1, 2), LIGHT),
        ("BACKGROUND", (0, 4), (-1, 4), LIGHT),
        ("BACKGROUND", (0, 6), (-1, 6), LIGHT),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("BOX", (0, 0), (-1, -1), 0.3, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, LINE),
    ]))
    story.append(tt)
    story.append(Spacer(1, 8))

    story.append(HBar("COLOUR KEY", usable))
    story.append(Spacer(1, 4))
    key = Table(
        [[
            Paragraph("<b>Yellow</b> = you type here.", s["Td"]),
            Paragraph("<b>Grey</b> = formulas, locked so they don't get wiped.", s["Td"]),
            Paragraph("<b>Orange tint</b> = example data — type over it.", s["Td"]),
        ]],
        colWidths=[usable / 3.0] * 3,
        hAlign="LEFT",
    )
    key.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), YELLOW),
        ("BACKGROUND", (1, 0), (1, 0), GREY),
        ("BACKGROUND", (2, 0), (2, 0), EXAMPLE),
        ("BOX", (0, 0), (-1, -1), 0.3, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(key)
    story.append(Paragraph(
        "Sheets are protected WITHOUT a password. Review &gt; Unprotect Sheet if you want to change the layout. Don't type over grey formula cells.",
        s["Small"],
    ))
    story.append(Spacer(1, 6))

    story.append(HBar("SET UP ONCE (ABOUT 10 MINUTES)", usable))
    story.append(Spacer(1, 3))
    story.append(_steps([
        ("1", "Open the file. In Google Sheets: upload it to Drive, right-click &gt; Open with &gt; Google Sheets."),
        ("2", "Roster Setup: type over the example name, pick your roster and the first day of a swing. Set how many days after the last day on swing your pay usually lands (check a payslip)."),
        ("3", "Pay per swing: pick how you'll enter pay. Best option is your actual take-home (net) from a payslip. The hourly estimate is a rough guide only — it does not calculate tax, super or HECS."),
        ("4", "Pay-Split: give every swing a job. Use a % or a fixed $. The sheet tells you if the split doesn't add to 100%."),
        ("5", "Monthly Budget: type your home bills and when the lumpy ones fall due (school, rego, insurance). The example is there so you can see a 1-pay month come up short before you type over it."),
        ("6", "Swing Expenses: parking, transfers, travel-day food, flights if you pay them. Company pays? = Yes keeps that line at $0."),
        ("7", "Savings Goals (optional): a target, what's already saved, and how much you'll put in each swing."),
    ], s, usable))

    story.append(PageBreak())
    story.append(HBar("EACH PAY DAY", usable))
    story.append(Spacer(1, 3))
    story.append(_steps([
        ("8", "If a swing was different (overtime, a short swing), type the actual take-home in the Pay override column on Roster Setup. Leave it blank to use your standard planning pay."),
        ("9", "On Pay-Split, move the dollar amounts into each account when the pay lands — so the house isn't waiting on the next swing."),
        ("10", "Glance at Monthly Budget. If a month is in the red, that's your heads-up to lean on the buffer rather than the savings or bills bucket."),
    ], s, usable))
    story.append(Spacer(1, 6))

    story.append(HBar("WHY SOME MONTHS LOOK TIGHT  (this is the point of the planner)", usable))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "On a 2 weeks on / 1 week off roster, pay lands roughly every three weeks. Over a year some calendar months get one pay and some get two. "
        "A bill that is fine in a two-pay month can put a one-pay month in the red — school fees and car rego are the usual suspects. "
        "The example data (clearly marked — type over it) is built so you can see this happen in January before you enter your own numbers. "
        "Nothing in the example is a recommended budget.",
        s["Body"],
    ))
    story.append(Spacer(1, 6))

    story.append(HBar("GOOGLE SHEETS", usable))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "Upload the .xlsx to Google Drive &gt; right-click &gt; Open with &gt; Google Sheets (or File &gt; Import). Formulas and dropdowns come across. "
        "Sheet protection and print areas don't — so print with File &gt; Print &gt; Current sheet, A4, Fit to width.",
        s["Body"],
    ))
    story.append(Spacer(1, 6))

    story.append(HBar("TROUBLESHOOTING", usable))
    story.append(Spacer(1, 3))
    trouble = [
        [Paragraph("<b>A cell won't let me type</b>", s["Td"]), Paragraph("It's a locked formula cell (grey). Type in the yellow or orange cells. Need to change the layout? Review &gt; Unprotect Sheet — no password.", s["Td"])],
        [Paragraph("<b>My roster isn't in the list</b>", s["Td"]), Paragraph("Pick Custom and type your days on and days off. Or add a new row on the Lists tab.", s["Td"])],
        [Paragraph("<b>The split doesn't add to 100%</b>", s["Td"]), Paragraph("If you mix % and $, the percentages apply to the full planning pay, not the leftover after the $ buckets. Tweak a value until the leftover is $0.00.", s["Td"])],
        [Paragraph("<b>A pay falls just after the 12-month window</b>", s["Td"]), Paragraph("The swing still lists if it starts inside the window. The monthly budget only counts pays that land inside the window — that's on purpose.", s["Td"])],
        [Paragraph("<b>The hourly estimate looks wrong</b>", s["Td"]), Paragraph("It's a rough guide only, not a payslip. Switch the method to take-home and type what actually landed.", s["Td"])],
    ]
    tr = Table(trouble, colWidths=[50 * mm, usable - 50 * mm], hAlign="LEFT")
    tr.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 1), (-1, 1), LIGHT),
        ("BACKGROUND", (0, 3), (-1, 3), LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.3, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(tr)
    story.append(Spacer(1, 8))

    story.append(HBar("THE FINE PRINT", usable))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "This is a general planning template, not financial, tax or legal advice, and it isn't made or endorsed by the ATO, ASIC or any employer. "
        "The hourly estimate does not calculate tax, super, HECS or FIFO allowances. Use your payslip take-home if you have it. "
        "You're responsible for your own budget and money decisions. Free, independent guidance: <b>moneysmart.gov.au</b>. "
        "If you're unsure, talk to a qualified adviser or a registered tax agent.",
        s["BodySm"],
    ))

    def foot(c, d):
        _footer(c, d, FOOTER_QSG)

    doc.build(story, onFirstPage=foot, onLaterPages=foot)
    return path


def _check(text, s):
    return Paragraph("☐   " + text, s["Check"])


def build_bonus(path: Path):
    s = styles()
    usable = A4[0] - 32 * mm
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=12 * mm, bottomMargin=12 * mm,
        title="Bonus — FIFO Money Checklist: first 90 days on swing",
        author="Digital Product Factory",
        subject="General info only — not financial, tax or legal advice",
    )
    story = []
    story.append(Paragraph("FIFO Money Checklist: first 90 days on swing", s["TitleNavy"]))
    story.append(Paragraph(
        "A plain list for FIFO workers and the family at home. Tick things off as you go. This is general information, not a financial plan and not advice.",
        s["Sub"],
    ))
    story.append(Paragraph(
        "Nothing here is about getting a FIFO job or writing a resume — it's for people already on a roster, sorting the money around the swing.",
        s["Small"],
    ))

    story.append(HBar("BEFORE THE FIRST SWING  (OR IN THE FIRST WEEK)", usable))
    story.append(Spacer(1, 3))
    for t in [
        "I know my roster (days on / days off) and the first day of the next swing.",
        "I know roughly how many days after the last day on swing the pay usually lands (check a payslip or ask payroll).",
        "I know which bits the company pays (flights, camp, airport parking) and which bits I pay.",
        "I've got a way to see payslips and rosters — app, email or a login — and someone at home can see them too if they help with the bills.",
        "I've got (or I'm opening) separate places for the split: bills, home/family, savings, a buffer for the swing off. Even four offsets or sub-accounts will do.",
        "Airport plan is sorted: parking, a lift, or a cab, and I know roughly what it costs each way.",
    ]:
        story.append(_check(t, s))
    story.append(Spacer(1, 4))

    story.append(HBar("THE FIRST PAY", usable))
    story.append(Spacer(1, 3))
    for t in [
        "I haven't treated the first fat pay as all spendable — the next one might be three weeks away, and a 1-pay month is coming at some point.",
        "I've run the pay-split (or a simple version of it) and moved money toward bills, home, savings and a buffer on the day it landed, or the day after.",
        "I've put enough in the 'buffer for time off' to get through the first R&amp;R without raiding the bills or savings bucket.",
        "I've noted the actual take-home on the Pay per swing tab (or the override column if this swing was unusual).",
    ]:
        story.append(_check(t, s))
    story.append(Spacer(1, 3))

    story.append(HBar("THE FIRST 30 DAYS", usable))
    story.append(Spacer(1, 3))
    for t in [
        "Every regular home bill is on the Monthly Budget tab (rent or mortgage, groceries, power, insurance, car, phone, kids, subscriptions).",
        "Lumpy bills have a due month: school, car rego, insurance annuals, rates. I've looked at which months only get one pay.",
        "If a month is in the red, I've got a plan that uses the buffer — not a panic spend from the next swing.",
        "The person who pays the home bills while I'm away has the roster dates and knows when money will land.",
        "Swing expenses I actually pay (parking, Ubers, travel-day food, camp extras) are written down, not guessed at the airport.",
    ]:
        story.append(_check(t, s))
    story.append(Spacer(1, 3))

    story.append(HBar("DAYS 30–90", usable))
    story.append(Spacer(1, 3))
    for t in [
        "I've checked the next tight month (Christmas, January school fees, holiday travel) and started parking a bit extra in the buffer or a goal.",
        "After three swings, I've looked at the split honestly: is the R&amp;R / fun bucket enough, or is it raiding the bills? Adjust it.",
        "If I'm putting money to savings goals, the amounts still fit inside the Savings bucket (or I've used another bucket on purpose).",
        "I've kept receipts or a note of work-related costs. Whether anything is claimable is a question for a registered tax agent — this planner doesn't do tax.",
        "If money stress is getting heavy, I'll talk to someone. MATES in Mining, Beyond Blue and moneysmart.gov.au are starting points — this checklist isn't a substitute for that.",
    ]:
        story.append(_check(t, s))
    story.append(Spacer(1, 3))

    story.append(HBar("HABITS THAT KEEP IT TIDY", usable))
    story.append(Spacer(1, 3))
    for t in [
        "On payday, move the split first — then spend what's left in the fun / R&amp;R bucket.",
        "Use the Pay override when a swing is actually different, rather than changing the standard planning pay.",
        "Don't spend the savings or offset bucket on the swing off if you can help it. That's what the buffer and fun buckets are for.",
        "Once a quarter, look 12 months ahead at the tight months and the goals. 15 minutes is enough.",
    ]:
        story.append(_check(t, s))
    story.append(Spacer(1, 5))

    story.append(HBar("THE FINE PRINT", usable))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "This is a general checklist, not financial, tax, legal or workplace advice, and it isn't made or endorsed by the ATO, ASIC, any employer or any support service named above. "
        "You're responsible for your own budget and money decisions. Free, independent guidance: moneysmart.gov.au. "
        "If you're unsure, talk to a qualified adviser or a registered tax agent.",
        s["BodySm"],
    ))

    def foot(c, d):
        _footer(c, d, FOOTER_BONUS)

    doc.build(story, onFirstPage=foot, onLaterPages=foot)
    return path


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "deliverables"
    root.mkdir(parents=True, exist_ok=True)
    q = build_quick_start(root / "Quick-Start-Guide.pdf")
    b = build_bonus(root / "Bonus-FIFO-Money-Checklist-First-90-Days.pdf")
    print("Wrote", q, q.stat().st_size, "pages check separately")
    print("Wrote", b, b.stat().st_size)
