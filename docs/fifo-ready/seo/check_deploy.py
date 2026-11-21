import os,re,json,sys
from bs4 import BeautifulSoup
A='/workspace/fifo-ready/site-preview'; D=sys.argv[1] if len(sys.argv)>1 else '/workspace/fifo-ready/site-seo-deploy'
ok=True
def err(*a):
    global ok; ok=False; print('FAIL',*a)
files=set(os.listdir(D))
def resolves(path):
    path=path.split('#')[0].split('?')[0]
    if path in ('','/'): return 'index.html' in files
    p=path.lstrip('/')
    full=os.path.join(D,p)
    return os.path.isfile(full) or os.path.isfile(full+'.html') or os.path.isfile(os.path.join(full,'index.html'))
nlinks=0
for f in sorted(x for x in files if x.endswith('.html')):
    s=open(os.path.join(D,f)).read(); soup=BeautifulSoup(s,'lxml')
    for tag,attr in (('a','href'),('link','href'),('img','src'),('script','src'),('form','action')):
        for t in soup.find_all(tag):
            h=t.get(attr)
            if not h: continue
            if h.startswith('https://getfifoready.com'): h=h[len('https://getfifoready.com'):] or '/'
            if h.startswith('/') and not h.startswith('//'):
                nlinks+=1
                if not resolves(h): err(f,'broken',h)
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
        try: json.loads(m)
        except Exception as e: err(f,'bad JSON-LD',e)
    if os.path.exists(os.path.join(A,f)):
        o=open(os.path.join(A,f)).read()
        if s.count('—')>o.count('—'): err(f,'em dash added')
        if s.count('–')>o.count('–'): err(f,'en dash added')
        so=sorted(a['href'] for a in BeautifulSoup(o,'lxml').find_all('a',href=re.compile('buy.stripe'))); sn=sorted(a['href'] for a in soup.find_all('a',href=re.compile('buy.stripe')))
        if so!=sn: err(f,'stripe links changed',so,sn)
        fo=[str(x) for x in BeautifulSoup(o,'lxml').find_all('form')]; fn=[str(x) for x in soup.find_all('form')]
        if fo!=fn: err(f,'form markup changed')
        # visible body unchanged except footer guides + pricing h1
        def body(x):
            b=BeautifulSoup(x,'lxml').body
            for g in b.select('.footer-guides'): g.decompose()
            return b.get_text(' ',strip=True)
        bo,bn=body(o),body(s)
        if f=='pricing.html': bo=bo.replace('Pricing The checker','FIFO resume help pricing The checker',1)
        if bo!=bn: err(f,'visible body text changed')
    else: print('new file',f)
for f in os.listdir(A):
    if f not in files: err('missing vs live',f)
sm=open(os.path.join(D,'sitemap.xml')).read()
for u in re.findall(r'<loc>(.*?)</loc>',sm):
    if not resolves(u.replace('https://getfifoready.com','') or '/'): err('sitemap url missing',u)
print('internal refs checked',nlinks,'sitemap urls',len(re.findall('<loc>',sm)))
rw=open(os.path.join(D,'index.html')).read().count('https://buy.stripe.com/fZu8wQbTT4Ob8O2eyJa3u07')
print('index Rewrite links',rw,'| resume-rewrite',open(os.path.join(D,'resume-rewrite.html')).read().count('fZu8wQbTT4Ob8O2eyJa3u07'))
print('forms:',[ (f,re.findall(r'<form[^>]*name="([^"]+)"',open(os.path.join(D,f)).read())) for f in sorted(files) if f.endswith('.html') and 'data-netlify' in open(os.path.join(D,f)).read()])
print('ALL OK' if ok else 'PROBLEMS')
