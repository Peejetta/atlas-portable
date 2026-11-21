import markdown, re, weasyprint, pathlib
src = pathlib.Path('top-third-checklist.md').read_text()
html = markdown.markdown(src, extensions=['md_in_html'])
html = html.replace('<li>[ ] ', '<li class="box">')
html = html.replace('<li><p>[ ] ', '<li class="box"><p>')
# split title block
css = """
@page { size: A4; margin: 16mm 16mm 16mm 16mm;
  @bottom-left { content: "getfifoready.com"; font: 8pt 'Barlow'; color:#8b97a8 }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 8pt 'Barlow'; color:#8b97a8 } }
body { font-family: 'Barlow', sans-serif; font-size: 10.2pt; line-height: 1.38; color:#1d2430; }
.header { background:#0a0e14; color:#f5f7fb; margin:-16mm -16mm 5mm -16mm; padding:9mm 16mm 7mm 16mm;
  border-bottom: 4px solid #ff7a32; display:flex; align-items:center; gap:6mm }
.header img { width: 26mm; height: 26mm; border-radius: 3mm }
.header h1 { font-family:'Archivo Black'; font-size: 21pt; margin:0 0 1.5mm 0; color:#fff; line-height:1.1 }
.header p { margin:0; color:#d8dee8; font-size:10pt }
.header p strong { color:#f4b942 }
h2 { font-family:'Archivo Black'; font-size: 12.5pt; color:#0a0e14; margin: 4.5mm 0 1.5mm 0;
  border-left: 4px solid #ff7a32; padding-left: 2.5mm; break-after: avoid }
p { margin: 1.2mm 0 }
ul { list-style:none; padding-left: 0; margin: 1mm 0 }
li { margin: 1.2mm 0; padding-left: 7mm; position: relative }
li.box::before { content:''; position:absolute; left:0.5mm; top:0.8mm; width:3.4mm; height:3.4mm;
  border:1.4px solid #e5641a; border-radius:0.8mm }
blockquote { margin: 1mm 0 2mm 0; padding: 2mm 3.5mm; background:#f3f5f8; border-left:3px solid #8b97a8; }
blockquote p { margin:0 }
.cta { background:#0a0e14; color:#f5f7fb; border-radius: 3mm; padding: 4mm 5mm; margin-top: 5mm; border-left: 5px solid #ff7a32; break-inside: avoid }
.cta p { margin: 1.3mm 0 } .cta strong { color:#f4b942 }
.cta p:last-child strong { color:#ff7a32; font-size: 12pt }
.tmpl { border:1.5px dashed #ff7a32; border-radius:2mm; padding: 2.5mm 4mm; background:#fff8f2; margin: 2mm 0 }
.tmpl p { margin: 1.2mm 0 }
.cta a { color:#ff7a32; text-decoration:none }
.tip { background:#fff4e0; border-left:4px solid #f4b942; border-radius:2mm; padding: 2.5mm 4mm; margin: 3mm 0; break-inside: avoid }
.tip p { margin: 0 }
.fine { font-size: 8pt; color:#5c6675; margin-top: 4mm }
"""
# build header from first h1 + next two paragraphs
m = re.match(r'\s*<h1>(.*?)</h1>\s*<p>(.*?)</p>\s*<p>(.*?)</p>', html, re.S)
header = f'<div class="header"><img src="logo.png"/><div><h1>{m.group(1)}</h1><p>{m.group(2)}</p><p style="font-size:9pt;color:#8b97a8;margin-top:1mm">{m.group(3)}</p></div></div>'
html = header + html[m.end():]
doc = f'<html><head><meta charset="utf-8"><style>{css}</style></head><body>{html}</body></html>'
pathlib.Path('top-third-checklist.html').write_text(doc)
weasyprint.HTML(string=doc, base_url='.').write_pdf('top-third-checklist.pdf')
