import os,re
import os as _o
S=_o.environ.get('SEO_DIR','/workspace/fifo-ready/site-seo-staged')+'/'; B='https://getfifoready.com'
pri={'index.html':'1.0','resume-rewrite.html':'0.9','pricing.html':'0.9','about.html':'0.8','how-to-actually-get-a-fifo-job.html':'0.8','what-tickets-do-you-need-for-mining.html':'0.8','how-to-get-fifo-job-australia.html':'0.8','faq.html':'0.7','sample-review.html':'0.7'}
low={'privacy.html','terms.html','refunds.html'}
urls=[]
for f in sorted(os.listdir(S)):
    if not f.endswith('.html'): continue
    s=open(S+f).read()
    if re.search(r'<meta name="robots" content="[^"]*noindex',s) or f=='404.html': continue
    m=re.search(r'<link rel="canonical" href="([^"]+)"',s); loc=m.group(1) if m else B+'/'+f[:-5]
    urls.append((loc,pri.get(f,'0.3' if f in low else '0.6')))
out='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
out+=''.join(f'  <url><loc>{l}</loc><lastmod>2026-10-20</lastmod><priority>{p}</priority></url>\n' for l,p in urls)+'</urlset>\n'
open(S+'sitemap.xml','w').write(out); print(len(urls),'urls in sitemap')
