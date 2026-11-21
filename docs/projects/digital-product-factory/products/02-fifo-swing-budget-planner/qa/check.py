"""QA the recalculated FIFO Swing planner (LibreOffice data_only workbook)."""
from decimal import Decimal as D, ROUND_HALF_UP
from datetime import date, datetime
import openpyxl
import sys
from pathlib import Path

def r2(x):
    return D(str(x)).quantize(D("0.01"), ROUND_HALF_UP)

EXPECTED = dict(
    days_on=14, days_off=7, cycle=21, swings=18, pays=17,
    planning=D("6750"), hours=168, gross_est=D("8946"), net_est=D("6750"),
    split_ok="Splits add to 100%",
    bills=D("1485"), home=D("1687.50"), savings=D("1012.50"),
    offset=D("1215"), fun=D("540"), buffer=D("810"), leftover=D("0"),
    income=D("114750"), home_year=D("67690"), swing_year=D("6320"),
    surplus=D("40740"), running=D("44740"), jan_sur=D("-180"),
    goal_left=D("162.50"),
)

MONTHS = {
    date(2026,11,1): (1, D("6750"), D("5370"), D("360"), D("1020"), D("5020")),
    date(2026,12,1): (2, D("13500"), D("5370"), D("720"), D("7410"), D("12430")),
    date(2027,1,1): (1, D("6750"), D("6570"), D("360"), D("-180"), D("12250")),
    date(2027,2,1): (1, D("6750"), D("6220"), D("360"), D("170"), D("12420")),
    date(2027,3,1): (2, D("13500"), D("5370"), D("720"), D("7410"), D("19830")),
    date(2027,4,1): (1, D("6750"), D("5370"), D("360"), D("1020"), D("20850")),
    date(2027,5,1): (2, D("13500"), D("5370"), D("720"), D("7410"), D("28260")),
    date(2027,6,1): (1, D("6750"), D("5370"), D("360"), D("1020"), D("29280")),
    date(2027,7,1): (2, D("13500"), D("6570"), D("920"), D("6010"), D("35290")),
    date(2027,8,1): (1, D("6750"), D("5370"), D("360"), D("1020"), D("36310")),
    date(2027,9,1): (2, D("13500"), D("5370"), D("720"), D("7410"), D("43720")),
    date(2027,10,1): (1, D("6750"), D("5370"), D("360"), D("1020"), D("44740")),
}

def as_date(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    return v

def main(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ok = True
    errs = []
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and v.startswith("#") and v != "#":
                    errs.append((ws.title, c.coordinate, v))
                    ok = False
    print("errors", errs[:15], "count", len(errs))

    rs, ps, sp, mb, g, ex = (wb[n] for n in [
        "Roster Setup", "Pay per swing", "Pay-Split", "Monthly Budget",
        "Savings Goals", "Swing Expenses",
    ])
    checks = {
        "days_on": rs["C8"].value,
        "days_off": rs["C9"].value,
        "cycle": rs["H8"].value,
        "swings": rs["H9"].value,
        "pays": rs["H10"].value,
        "planning": ps["C33"].value,
        "hours": ps["C27"].value,
        "gross_est": ps["C29"].value,
        "net_est": ps["C30"].value,
        "split_ok": sp["D6"].value,
        "bills": sp["F10"].value,
        "home": sp["F11"].value,
        "savings": sp["F12"].value,
        "offset": sp["F13"].value,
        "fun": sp["F14"].value,
        "buffer": sp["F15"].value,
        "leftover": sp["F18"].value,
        "income": mb["D46"].value,
        "home_year": mb["E46"].value,
        "swing_year": mb["F46"].value,
        "surplus": mb["H46"].value,
        "running": mb["I46"].value,
        "jan_sur": mb["H36"].value,
        "goal_left": g["D23"].value,
    }
    for k, exp in EXPECTED.items():
        got = checks[k]
        if isinstance(exp, D):
            match = r2(got) == exp
        else:
            match = got == exp
        ok &= match
        print(f"  {k:12} exp {exp!s:>12} got {got!s:>12}  {'OK' if match else 'MISMATCH'}")

    for r in range(34, 46):
        md = as_date(mb.cell(r, 2).value)
        got = (mb.cell(r, 3).value, r2(mb.cell(r, 4).value), r2(mb.cell(r, 5).value),
               r2(mb.cell(r, 6).value), r2(mb.cell(r, 8).value), r2(mb.cell(r, 9).value))
        exp = MONTHS[md]
        match = got == exp
        ok &= match
        if not match:
            print("  MONTH FAIL", md, "exp", exp, "got", got)
    print("tightest", mb["N8"].value)
    print("ALL OK" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else str(
        Path(__file__).resolve().parent / "recalc" / "fifo-in.xlsx"
    )
    raise SystemExit(main(path))
