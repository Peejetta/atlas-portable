import os,re,json,sys
from bs4 import BeautifulSoup
d=sys.argv[1] if len(sys.argv)>1 else '/workspace/fifo-ready/site-preview'
sm=open(os.path.join(d,'sitemap.xml')).read() if os.path.exists(os.path.join(d,'sitemap.xml')) else ''
rows=[]
pages=sorted(f for f in os.listdir(d) if f.endswith('.html'))
inbound={p:0 for p in pages}
for f in pages:
    s=BeautifulSoup(open(os.path.join(d,f)).read(),'lxml')
    for a in s.find_all('a',href=True):
        h=a['href'].split('#')[0].split('?')[0]
        if h.startswith('https://getfifoready.com'):h=h[len('https://getfifoready.com'):]
        if h.startswith('/') :
            n=h.strip('/') or 'index'
            if not n.endswith('.html'):n+='.html'
            if n in inbound and n!=f: inbound[n]+=1
for f in pages:
    s=BeautifulSoup(open(os.path.join(d,f)).read(),'lxml')
    t=s.title.string.strip() if s.title and s.title.string else ''
    md=s.find('meta',attrs={'name':'description'});md=md['content'] if md else ''
    rob=s.find('meta',attrs={'name':'robots'});rob=rob['content'] if rob else ''
    can=s.find('link',rel='canonical');can=can['href'] if can else ''
    og=sorted(m['property'] for m in s.find_all('meta',property=re.compile('^og:')))
    tw=len(s.find_all('meta',attrs={'name':re.compile('^twitter:')}))
    h1=[h.get_text(' ',strip=True) for h in s.find_all('h1')]
    h2=len(s.find_all('h2'))
    types=[]
    for sc in s.find_all('script',type='application/ld+json'):
        try:
            j=json.loads(sc.string);types+= [x.get('@type') for x in (j if isinstance(j,list) else j.get('@graph',[j]))]
        except Exception as e: types.append('INVALID')
    body=s.body
    for x in body.find_all(['script','style']):x.decompose()
    for x in body.select('[hidden]'):x.decompose()
    wc=len(body.get_text(' ',strip=True).split())
    internal=len([a for a in body.find_all('a',href=True) if a['href'].startswith('/') or 'getfifoready.com' in a['href']])
    imgs=body.find_all('img');noalt=len([i for i in imgs if not i.get('alt')])
    insm=('/'+f in sm) or (f=='index.html' and 'getfifoready.com/<' in sm)
    rows.append(dict(page=f,title=t,tlen=len(t),desc=md,dlen=len(md),robots=rob,canonical=can,og=','.join(o[3:] for o in og),twitter=tw,h1=h1,h2=h2,schema=','.join(map(str,types)),words=wc,internal_out=internal,inbound=inbound[f],img_noalt=noalt,in_sitemap=insm))
json.dump(rows,open('/tmp/audit_%s.json'%os.path.basename(d),'w'),indent=1)
for r in rows: print(r)
