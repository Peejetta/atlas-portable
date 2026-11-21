import re, zipfile, docx
from docx.oxml.ns import qn
lines=open('/workspace/brief_full.txt').read().split('\n')
src='\n'.join(lines[40:])  # from draft title onward (draft + appendix + refs + data pack)
norm=lambda s: s.replace('\u2011','-').replace('\u2013','-').replace('\u2212','-')
pat=r'~?[+\-\u2212]?\d[\d,.]*(?:e\d+)?(?:x|%)?'
nums=sorted(set(norm(m).strip('.,') for m in re.findall(pat,src)))
path='/workspace/ops/gigs/whitepaper/draft/White-paper-PJ-Adami-v1.docx'
z=zipfile.ZipFile(path)
def xtext(name):
    x=z.read(name).decode(); return ' '.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>',x))
full=norm(xtext('word/document.xml')+' '+xtext('word/footnotes.xml'))
d=docx.Document(path)
# paper-only text (before Editor Notes)
ps=[]; 
for el in d.element.body.iterchildren():
    if el.tag==qn('w:p'): ps.append(('p',docx.text.paragraph.Paragraph(el,d)))
    elif el.tag==qn('w:tbl'): ps.append(('t',docx.table.Table(el,d)))
idx={p.text:i for i,(k,p) in enumerate(ps) if k=='p'}
ed=idx['Editor Notes']
paper=norm(' '.join((p.text if k=='p' else ' '.join(c.text for r in p.rows for c in r.cells)) for k,p in ps[:ed]))+' '+norm(xtext('word/footnotes.xml'))
def tokens(t): return set(norm(m).strip('.,') for m in re.findall(pat,t))
ptok=tokens(paper)
missing=[n for n in nums if n not in ptok and n not in paper]
print('source number strings:',len(nums)); print('missing from paper:',missing)
# word counts
def wc(s): return len(re.findall(r"[A-Za-z0-9][\w'’.\-×²→+~\[\],]*",s))
ma=idx['Methodology appendix']; first=idx['Where pretraining gains came from, 2019–2025']
main=[p.text for k,p in ps[first+3:ma] if k=='p' and p.style.name=='Normal' and not p.text.startswith('Figure 1.') and p.text.strip()]
refs=idx['References']
app=[p.text for k,p in ps[ma+1:refs] if k=='p' and p.style.name=='Normal' and not p.text.startswith('Table A') and p.text.strip()]
fn=xtext('word/footnotes.xml')
print('main words',sum(wc(t) for t in main),'| footnotes',wc(fn),'| appendix prose',sum(wc(t) for t in app))
x=''.join(z.read(n).decode('utf-8','ignore') for n in z.namelist() if n.endswith('.xml'))
print('em dashes in docx xml:',x.count('\u2014'), '| &#8212;',x.count('&#8212;'))
low=paper.lower()
for w in ['delve','landscape','pivotal',"it's worth noting",'worth noting','in conclusion','not just','but rather','outline','draft','brief','pack','supplied','notes']:
    if w in low: print('PHRASE FOUND:',w,[m.start() for m in re.finditer(re.escape(w),low)][:3])
print(re.findall(r'[^.]*\bnot [^.,;]{1,40}, but [^.]*\.',paper))
