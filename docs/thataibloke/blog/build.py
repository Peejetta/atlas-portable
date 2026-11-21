import re,html,json,sys,datetime
SITE='/workspace/funnel/site/'
tpl=open(SITE+'blog-fifo-ai.html').read()
head=tpl.split('<article class="article">')[0]
tail='</article>'+tpl.split('</article>')[1]
def inline(t):
    t=html.escape(t,quote=False)
    t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    return t
def md(body):
    body=body.split('## X teaser')[0]
    out=[];ul=None;code=None
    for ln in body.strip().split('\n'):
        s=ln.rstrip()
        if s.startswith('```'):
            if code is None: code=[]
            else:
                out.append('<pre class="prompt" style="white-space:pre-wrap;background:#f4f4f2;border-radius:8px;padding:1em;overflow-x:auto">'+html.escape('\n'.join(code),quote=False)+'</pre>');code=None
            continue
        if code is not None: code.append(ln);continue
        m1=re.match(r'(\d+)\. (.*)',s)
        if s.startswith('- ') or (m1 and not s.startswith('## ')):
            kind='ul' if s.startswith('- ') else 'ol'
            if ul!=kind:
                if ul: out.append('</'+ul+'>')
                out.append('<'+kind+' class="tips">');ul=kind
            out.append('<li>'+inline(s[2:] if kind=='ul' else m1.group(2))+'</li>');continue
        if ul: out.append('</'+ul+'>');ul=None
        if not s: continue
        if s.startswith('## '): out.append('<h2>'+inline(s[3:])+'</h2>')
        else: out.append('<p>'+inline(s)+'</p>')
    if ul: out.append('</'+ul+'>')
    return '\n'.join(out)
posts=[]
for f in sys.argv[1:]:
    raw=open('/workspace/thataibloke/blog/'+f).read()
    hdr,body=raw.split('\n\n',1)
    m=dict(l.split(': ',1) for l in hdr.split('\n'))
    t,slug,d=m['title'],m['slug'],m['description']
    pub=m.get('date') or datetime.date.today().isoformat()  # add 'date: YYYY-MM-DD' to the .md header (publish day); defaults to build day
    pd=datetime.date.fromisoformat(pub);nice=f"{pd.day} {pd.strftime('%B %Y')}"
    h=head
    h=re.sub(r'<title>.*?</title>',f'<title>{html.escape(t)} | That AI Bloke</title>',h)
    h=re.sub(r'(<meta name="description" content=")[^"]*',lambda x:x.group(1)+html.escape(d,quote=True),h)
    h=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda x:x.group(1)+html.escape(t,quote=True),h)
    h=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda x:x.group(1)+html.escape(d,quote=True),h)
    h=h.replace('https://thataibloke.com/blog/fifo-ai','https://thataibloke.com/blog/'+slug)
    ld=json.dumps({"@context":"https://schema.org","@type":"BlogPosting","headline":t,"description":d,"author":{"@type":"Person","name":"PJ Adami"},"publisher":{"@type":"Organization","name":"That AI Bloke"},"datePublished":pub,"url":"https://thataibloke.com/blog/"+slug,"image":"https://thataibloke.com/og-image.png"})
    h=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">\n'+ld.replace('\\','\\\\')+'\n</script>',h,flags=re.S)
    page=h+'<article class="article">\n<p class="note">Blog</p>\n<h1>'+html.escape(t)+'</h1>\n<p class="byline">By <strong>PJ Adami</strong> · That AI Bloke · Gold Coast, QLD · <time datetime="'+pub+'">'+nice+'</time></p>\n'+md(body)+'\n'+tail
    open(SITE+f'blog-{slug}.html','w').write(page)
    posts.append((slug,t,d,pub))
print(posts)
