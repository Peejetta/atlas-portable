import re, copy
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml.ns import qn
from docx.oxml import parse_xml, OxmlElement
from content import *
from notes import *

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
for m in ('left_margin','right_margin'): setattr(sec,m,Inches(1.0))
sec.top_margin=sec.bottom_margin=Inches(1.0)
st=doc.styles['Normal']; st.font.name='Georgia'; st.font.size=Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'),'Georgia')
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.2
for name,size in (('Title',24),('Heading 1',16),('Heading 2',13),('Heading 3',11.5)):
    s=doc.styles[name]; s.font.name='Georgia'; s.font.size=Pt(size); s.font.color.rgb=RGBColor(0x1F,0x2A,0x44)
    rf=s.element.rPr.rFonts
    for a in ('w:ascii','w:hAnsi','w:eastAsia','w:cs'): rf.set(qn(a),'Georgia')
    rf.attrib.pop(qn('w:asciiTheme'),None); rf.attrib.pop(qn('w:hAnsiTheme'),None)

# footnotes part
fxml=(f'<w:footnotes xmlns:w="{W}">'
 '<w:footnote w:type="separator" w:id="-1"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:separator/></w:r></w:p></w:footnote>'
 '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>'
 '</w:footnotes>')
froot=parse_xml(fxml)
FN_CT='application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml'
fpart=Part(PackURI('/word/footnotes.xml'),FN_CT,b'',doc.part.package)
doc.part.relate_to(fpart,RT.FOOTNOTES)
fn_id=[0]
def esc(t): return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def add_footnote(par,text):
    fn_id[0]+=1; i=fn_id[0]
    froot.append(parse_xml(f'<w:footnote xmlns:w="{W}" w:id="{i}"><w:p><w:pPr><w:spacing w:after="60" w:line="240" w:lineRule="auto"/></w:pPr>'
      f'<w:r><w:rPr><w:vertAlign w:val="superscript"/><w:sz w:val="18"/></w:rPr><w:footnoteRef/></w:r>'
      f'<w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:t xml:space="preserve"> {esc(text)}</w:t></w:r></w:p></w:footnote>'))
    par._p.append(parse_xml(f'<w:r xmlns:w="{W}"><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:footnoteReference w:id="{i}"/></w:r>'))

def para(text, style=None, highlight=False, italic=False, align=None, size=None):
    p=doc.add_paragraph(style=style)
    parts=re.split(r'\[\[FN:(.*?)\]\]',text)
    for k,seg in enumerate(parts):
        if k%2==0:
            if seg:
                r=p.add_run(seg); r.italic=italic
                if size: r.font.size=Pt(size)
                if highlight: r.font.highlight_color=WD_COLOR_INDEX.YELLOW
        else: add_footnote(p,seg)
    if align: p.alignment=align
    return p

def table(caption,rows,fs=9):
    c=para(caption,italic=True,size=9.5); c.paragraph_format.keep_with_next=True
    t=doc.add_table(rows=len(rows),cols=len(rows[0])); t.style='Light Grid Accent 1' if 'Light Grid Accent 1' in [s.name for s in doc.styles] else 'Table Grid'
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,row in enumerate(rows):
        for j,v in enumerate(row):
            cell=t.cell(i,j); cell.text=''
            r=cell.paragraphs[0].add_run(v); r.font.size=Pt(fs); r.bold=(i==0)
            cell.paragraphs[0].paragraph_format.space_after=Pt(2)
    doc.add_paragraph()

# --- Paper
doc.add_paragraph(TITLE,style='Title')
para(SUBTITLE,italic=True,size=13)
para(DATE,size=10)
for kind,txt in MAIN:
    if kind=='h': doc.add_heading(txt,level=1)
    elif kind=='p': para(txt)
    elif kind=='fig':
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture('fig1.png',width=Inches(6.0)); p.paragraph_format.keep_with_next=True
        para(txt,italic=True,size=9.5)
doc.add_page_break()
doc.add_heading('Methodology appendix',level=1)
tabs={'tableA1':TABLE_A1,'tableA2':TABLE_A2,'tableA3':TABLE_A3,'tableA4':TABLE_A4}
for kind,txt in APPENDIX:
    if kind=='h2': doc.add_heading(txt,level=2)
    elif kind=='p': para(txt)
    else:
        cap,rows=tabs[kind]; table(cap,rows,fs=8 if kind=='tableA4' else 9)
doc.add_heading('References',level=1)
for r in REFS:
    p=para(r); p.paragraph_format.space_after=Pt(3)

# --- Editor notes
doc.add_page_break()
doc.add_heading('Editor Notes',level=1)
para('These notes are for the editor and client and are not part of the paper.',italic=True)
doc.add_heading('(a) Source map',level=2)
table('Where each number and external claim in the paper comes from.',[['Claim or number','Where it appears in the paper','Source in the brief']]+SOURCE_MAP,fs=8.5)
doc.add_heading('(b) Issues for the authors (writing direction 9)',level=2)
para('I left the paper text as the source has it. Each item below is something the authors may want to look at before publication.',italic=True)
for i,x in enumerate(ISSUES,1):
    p=para(f'{i}. {x}'); p.paragraph_format.left_indent=Inches(0.25); p.paragraph_format.first_line_indent=Inches(-0.25)

# --- Process note
doc.add_heading('Process note',level=1)
para('Grok Bot (an AI assistant) was used to extract the brief and data, produce a first-pass rewrite, and check every figure against the source; I reviewed and edited the draft, chose the structure, voice and examples, and wrote the Editor Notes.',highlight=True)
para('I did not do any online research for this paper beyond the material provided in this pack.',highlight=True)
para('Signed: Peter Adami',highlight=True)
para('Date: 30 October 2026',highlight=True)

# write footnotes blob & save
from lxml import etree
fpart._blob=etree.tostring(froot,xml_declaration=True,encoding='UTF-8',standalone=True)
out='/workspace/ops/gigs/whitepaper/draft/White-paper-PJ-Adami-v1.docx'
doc.core_properties.author='Peter Adami'; doc.core_properties.title=TITLE
doc.save(out); print('saved',out,'footnotes',fn_id[0])
