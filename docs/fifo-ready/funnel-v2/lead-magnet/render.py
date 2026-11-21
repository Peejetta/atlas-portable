import markdown, re, pathlib, subprocess
here = pathlib.Path(__file__).parent
src = (here / '10-second-resume-check.md').read_text()
html = markdown.markdown(src, extensions=['md_in_html'])
html = html.replace('<li>[ ] ', '<li class="box">')
m = re.match(r'\s*<h1>(.*?)</h1>\s*<p>(.*?)</p>', html, re.S)
sub, by = m.group(2).split('\n', 1)
header = f'<div class="header"><img src="logo.png"/><div><h1>{m.group(1)}</h1><p>{sub.strip()}</p><p class="by">{by.strip()}</p></div></div>'
html = header + html[m.end():]
css = """
@page { size: A4; margin: 13mm 15mm 14mm 15mm;
  @bottom-left { content: "getfifoready.com/free-resume-check"; font: 8pt 'Barlow'; color:#8b97a8 }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 8pt 'Barlow'; color:#8b97a8 } }
* { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'Barlow', sans-serif; font-size: 10pt; line-height: 1.36; color:#1d2430; margin:0 }
.header { background:#0a0e14; color:#f5f7fb; padding:6mm 7mm; border-radius:3mm;
  border-bottom: 4px solid #ff7a32; display:flex; align-items:center; gap:6mm; margin-bottom:4mm }
.header img { width: 22mm; height: 22mm; border-radius: 3mm }
.header h1 { font-family:'Archivo Black'; font-size: 22pt; margin:0 0 1.5mm 0; color:#fff; line-height:1.05 }
.header p { margin:0; color:#d8dee8; font-size:10.5pt } .header p strong { color:#f4b942 }
.header p.by { font-size:9pt; color:#8b97a8; margin-top:1mm }
h2 { font-family:'Archivo Black'; font-size: 11.5pt; color:#0a0e14; margin: 3.8mm 0 1.2mm 0;
  border-left: 4px solid #ff7a32; padding-left: 2.5mm; break-after: avoid }
p { margin: 1.1mm 0 }
ul { list-style:none; padding-left: 0; margin: 0.8mm 0 }
li { margin: 1mm 0; padding-left: 7mm; position: relative }
li.box::before { content:''; position:absolute; left:0.5mm; top:0.7mm; width:3.4mm; height:3.4mm;
  border:1.4px solid #e5641a; border-radius:0.8mm }
.tip { background:#fff4e0; border-left:4px solid #f4b942; border-radius:2mm; padding: 2.5mm 4mm; margin: 3mm 0; break-inside: avoid }
.tip p { margin: 1mm 0 }
.cta { background:#0a0e14; color:#f5f7fb; border-radius: 3mm; padding: 3.5mm 5mm; margin-top: 3.5mm; border-left: 5px solid #ff7a32; break-inside: avoid }
.cta p { margin: 1.2mm 0 } .cta strong { color:#f4b942 }
.cta p:last-child strong { color:#ff7a32; font-size: 12pt }
.tmpl { border:1.5px dashed #ff7a32; border-radius:2mm; padding: 2mm 4mm; background:#fff8f2; margin: 2mm 0 }
.tmpl p { margin: 1.1mm 0 }
.fine { font-size: 7.6pt; color:#5c6675; margin-top: 3mm }
.pagebreak { break-before: page }
"""
# force page 2 to start at "Your score"
html = html.replace('<h2>Your score</h2>', '<h2 class="pagebreak">Your score</h2>')
doc = f'<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>The 10-Second Resume Check | Get FIFO Ready</title><style>{css}</style></head><body>{html}</body></html>'
out = here / '10-second-resume-check.html'
out.write_text(doc)
pdf = here.parent / '10-second-resume-check.pdf'
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={pdf}', out.as_uri()], check=True, capture_output=True)
print('ok', pdf)
