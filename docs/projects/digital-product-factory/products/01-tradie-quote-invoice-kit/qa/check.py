from decimal import Decimal as D, ROUND_HALF_UP
import openpyxl, sys
def r2(x): return D(str(x)).quantize(D("0.01"), ROUND_HALF_UP)
def expected(gst):
    mk=D("0.25"); lines=[(145,1),(38.5,6),(18.9,6),(14.5,2),(2.1,30),(15,1),(12,1)]
    J=[r2(D(str(c))*(1+mk)) for c,q in lines]; mat=sum(r2(j*q) for j,(c,q) in zip(J,lines))
    lab=r2(D("6.5")*95); cont=r2((mat+lab)*D("0.05")); sf=1+D("0.05")
    sub=sum(r2(r2(j*sf)*q) for j,(c,q) in zip(J,lines))+r2(D("6.5")*r2(95*sf))+80+40
    g=r2(sub*D("0.1")) if gst else D(0); tot=sub+g; dep=r2(tot*D("0.3"))
    cost=sum(r2(D(str(c))*q) for c,q in lines)+r2(D("6.5")*45)+15
    return dict(mat=mat,sub=sub,gst=g,tot=tot,dep=dep,bal=tot-dep,profit=sub-cost)
ok=True
for name,gst in [("recalc/kit_gst_yes.xlsx",True),("recalc/kit_gst_no.xlsx",False)]:
    wb=openpyxl.load_workbook(name,data_only=True); qc=wb["Quote Calculator"]; q=wb["Quote"]; inv=wb["Invoice"]; jt=wb["Job Tracker"]
    e=expected(gst)
    got=dict(mat=qc["K39"].value,sub=qc["K51"].value,gst=qc["K52"].value,tot=qc["K53"].value,dep=qc["K54"].value,bal=qc["K55"].value,profit=qc["K62"].value)
    print(name)
    for k in e:
        m = abs(D(str(got[k]))-e[k])<D("0.005"); ok&=m; print(f"  {k:7} exp {e[k]:>9} got {got[k]:>9}  {'OK' if m else 'MISMATCH'}")
    print("  margin", qc["K63"].value, qc["B66"].value)
    print("  Quote title:", q["C1"].value, "| inv title:", inv["C1"].value, "|", inv["C3"].value)
    printed=[(q[f"B{r}"].value,q[f"C{r}"].value,q[f"D{r}"].value,q[f"E{r}"].value) for r in range(19,43) if q[f"B{r}"].value]
    s=sum(D(str(x[3])) for x in printed); print("  printed lines", len(printed), "sum", s, "OK" if s==e["sub"] else "MISMATCH")
    for r in range(18,60):
        vals=[inv[f"{c}{r}"].value for c in "BCDE"]
        if any(v not in (None,"") for v in vals) and r>42: print("   INV",r,vals)
    print("  checks:", inv["G2"].value, "|", inv["G3"].value)
    print("  JT summary:", [jt.cell(6,c).value for c in range(2,12)])
    errs=[(ws.title,c.coordinate,c.value) for ws in wb for row in ws.iter_rows() for c in row if isinstance(c.value,str) and c.value.startswith(("#","Err:"))]
    print("  errors:", errs[:10])
print("ALL OK" if ok else "FAIL")
