import re
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY=RGBColor(0x12,0x2B,0x4A); ACC=RGBColor(0x0E,0x7C,0x86); GREY=RGBColor(0x55,0x55,0x55)
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
for m in ('left_margin','right_margin'): setattr(sec,m,Cm(2))
sec.top_margin=Cm(1.8); sec.bottom_margin=Cm(1.8)
st=doc.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'),'Calibri')
st.paragraph_format.space_after=Pt(4)
for lvl,size,col in ((1,22,NAVY),(2,15,NAVY),(3,12,ACC)):
    h=doc.styles[f'Heading {lvl}']; h.font.name='Calibri'; h.font.size=Pt(size); h.font.color.rgb=col; h.font.bold=True
    h.element.rPr.rFonts.set(qn('w:asciiTheme'),'') if False else None
    rf=h.element.rPr.rFonts; rf.set(qn('w:ascii'),'Calibri'); rf.set(qn('w:hAnsi'),'Calibri')
    h.paragraph_format.space_before=Pt(14 if lvl<3 else 8); h.paragraph_format.space_after=Pt(4)

def shade(cell,hexc):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd')
    sh.set(qn('w:val'),'clear'); sh.set(qn('w:color'),'auto'); sh.set(qn('w:fill'),hexc); tcPr.append(sh)

def add_link(par,text,url,bold=False):
    part=par.part; rid=part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
    hl=OxmlElement('w:hyperlink'); hl.set(qn('r:id'),rid)
    r=OxmlElement('w:r'); rPr=OxmlElement('w:rPr')
    c=OxmlElement('w:color'); c.set(qn('w:val'),'0E7C86'); rPr.append(c)
    u=OxmlElement('w:u'); u.set(qn('w:val'),'single'); rPr.append(u)
    r.append(rPr); t=OxmlElement('w:t'); t.text=text; t.set(qn('xml:space'),'preserve'); r.append(t); hl.append(r); par._p.append(hl)

TOK=re.compile(r'(\*\*.+?\*\*|\*[^*\s][^*]*?\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|https?://[^\s)]+)')
def inline(par,text,size=None,color=None,italic=False,bold=False):
    for part in TOK.split(text):
        if not part: continue
        b,i=bold,italic
        if part.startswith('**') and part.endswith('**'): part=part[2:-2]; b=True
        elif part.startswith('`'): part=part[1:-1]
        elif re.match(r'\[[^\]]+\]\([^)]+\)$',part):
            m=re.match(r'\[([^\]]+)\]\(([^)]+)\)',part); add_link(par,m.group(1),m.group(2)); continue
        elif part.startswith('http'):
            add_link(par,part,part); continue
        elif part.startswith('*') and part.endswith('*') and len(part)>2: part=part[1:-1]; i=True
        # nested bold inside italic
        for sub in re.split(r'(\*\*.+?\*\*)',part):
            if not sub: continue
            bb=b
            if sub.startswith('**'): sub=sub[2:-2]; bb=True
            r=par.add_run(sub); r.bold=bb; r.italic=i
            if size: r.font.size=Pt(size)
            if color: r.font.color.rgb=color

lines=open('ai-growth-plan.md').read().split('\n')
i=0; quote=[]
def flush_quote():
    global quote
    if not quote: return
    t=doc.add_table(rows=1,cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    c=t.rows[0].cells[0]; c.width=Cm(17); shade(c,'EEF6F7'); c.paragraphs[0].text=''
    first=True
    for q in quote:
        p=c.paragraphs[0] if first else c.add_paragraph(); first=False
        p.paragraph_format.space_after=Pt(2)
        inline(p,q,size=10.5)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
    quote=[]
while i<len(lines):
    ln=lines[i]
    if ln.startswith('>'):
        quote.append(ln[1:].strip()); i+=1; continue
    flush_quote()
    if ln.strip()=='' : i+=1; continue
    if ln.strip()=='---':
        p=doc.add_paragraph(); pPr=p._p.get_or_add_pPr(); bd=OxmlElement('w:pBdr'); b=OxmlElement('w:bottom')
        for k,v in (('val','single'),('sz','6'),('space','1'),('color','BBBBBB')): b.set(qn('w:'+k),v)
        bd.append(b); pPr.append(bd); i+=1; continue
    m=re.match(r'(#{1,3}) (.*)',ln)
    if m:
        lvl=len(m.group(1)); h=doc.add_heading(level=lvl); inline(h,m.group(2))
        if lvl==1: h.alignment=WD_ALIGN_PARAGRAPH.LEFT
        i+=1; continue
    if ln.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].startswith('|'):
            cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-{2,}:?',c) for c in cells): rows.append(cells)
            i+=1
        ncol=len(rows[0]); t=doc.add_table(rows=len(rows),cols=ncol); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
        for r,row in enumerate(rows):
            for c in range(ncol):
                cell=t.rows[r].cells[c]; txt=row[c] if c<len(row) else ''
                p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(1)
                if r==0:
                    shade(cell,'122B4A'); inline(p,txt.replace('**',''),size=9.5,color=RGBColor(255,255,255),bold=True)
                else:
                    if r%2==0: shade(cell,'F4F6F8')
                    inline(p,txt,size=9.5)
        # proportional widths
        tot=17.0
        lens=[max(11,min(60,sum(len(rw[c]) if c<len(rw) else 0 for rw in rows)/len(rows))) for c in range(ncol)]
        lens=[l**0.7 for l in lens]; S=sum(lens)
        t.autofit=False
        for c in range(ncol):
            w=Cm(tot*lens[c]/S)
            for rw in t.rows: rw.cells[c].width=w
            t._tbl.tblGrid.findall(qn('w:gridCol'))[c].set(qn('w:w'),str(int(w.twips if hasattr(w,'twips') else w/635)))
        doc.add_paragraph().paragraph_format.space_after=Pt(2)
        continue
    m=re.match(r'(\s*)[-•] (.*)',ln)
    if m:
        lvl=len(m.group(1))//2; txt=m.group(2)
        txt=txt.replace('[ ] ','☐ ')
        p=doc.add_paragraph(style='List Bullet 2' if lvl else 'List Bullet'); p.paragraph_format.space_after=Pt(2)
        inline(p,txt); i+=1; continue
    m=re.match(r'(\d+)\. (.*)',ln)
    if m:
        p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(0.6); p.paragraph_format.first_line_indent=Cm(-0.6); p.paragraph_format.space_after=Pt(2)
        r=p.add_run(m.group(1)+'.  '); r.bold=True
        inline(p,m.group(2)); i+=1; continue
    p=doc.add_paragraph(); inline(p,ln.rstrip().rstrip('\\').rstrip())
    if ln.startswith('**Prepared') or ln.startswith('**Goal'): 
        for r in p.runs: r.font.color.rgb=GREY
    i+=1
flush_quote()
# footer
fp=sec.footer.paragraphs[0]; fp.text='@ThatAIBloke · 90-Day Growth Plan · October 2026'; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in fp.runs: r.font.size=Pt(8); r.font.color.rgb=GREY
doc.save('ai-growth-plan.docx')
