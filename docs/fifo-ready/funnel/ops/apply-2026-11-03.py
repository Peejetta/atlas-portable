import re,json,html,os
V2="/workspace/funnel/site-v2/"; SRC="/workspace/funnel/redesign-src-v2/"
DATES={"fifo-ai":"2026-10-18","one-line-better-ai-answers":"2026-10-23","prompt-that-doesnt-need-rewrites":"2026-10-23","tradie-ai-prompts":"2026-10-24","is-this-photo-real":"2026-10-30"}
def nice(d):
    import datetime;x=datetime.date.fromisoformat(d);return f"{x.day} {x.strftime('%B %Y')}"
def rw(p,fn):
    s=open(p).read();t=fn(s)
    assert t!=s, p
    open(p,"w").write(t)
# 1 links
rw(V2+"links.html",lambda s:s.replace('href="/#packages"','href="/#pricing"'))
# 2 homepage schema (template)
def home(s):
    faqs=re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>',s)
    assert len(faqs)==10,len(faqs)
    def txt(h): return html.unescape(re.sub(r'<[^>]+>','',h))
    faq={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":txt(q),"acceptedAnswer":{"@type":"Answer","text":txt(a)}} for q,a in faqs]}
    org={"@context":"https://schema.org","@type":"ProfessionalService","name":"That AI Bloke","url":"https://thataibloke.com/",
     "logo":"https://thataibloke.com/assets/that-ai-bloke-avatar.webp","image":"https://thataibloke.com/og-image.png","email":"pj@thataibloke.com",
     "description":"Done-for-you missed-call text-back, after-hours replies, quote follow-ups and review requests for Australian tradies, set up in the tools they already use.",
     "serviceType":"Missed-call text-back and lead follow-up setup","areaServed":{"@type":"Country","name":"Australia"},
     "address":{"@type":"PostalAddress","addressLocality":"Gold Coast","addressRegion":"QLD","addressCountry":"AU"},
     "founder":{"@type":"Person","name":"PJ Adami","sameAs":["https://www.linkedin.com/in/pj-adami-a03477444"]},
     "sameAs":["https://x.com/ThatAIBloke","https://www.linkedin.com/in/pj-adami-a03477444"],
     "makesOffer":{"@type":"Offer","name":"Never Miss a Job Setup","price":"1490","priceCurrency":"AUD","url":"https://thataibloke.com/#pricing"}}
    new='<script type="application/ld+json">\n'+json.dumps(org,ensure_ascii=False)+'\n</script>\n<script type="application/ld+json">\n'+json.dumps(faq,ensure_ascii=False)+'\n</script>'
    return re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:new,s,count=1,flags=re.S)
rw(SRC+"index.tpl.html",home)
# 3 blog dates
for slug,d in DATES.items():
    def b(s):
        def ld(m):
            j=json.loads(m.group(1));j["datePublished"]=d;j["url"]="https://thataibloke.com/blog/"+slug;j["image"]="https://thataibloke.com/og-image.png"
            return '<script type="application/ld+json">\n'+json.dumps(j,ensure_ascii=False)+'\n</script>'
        s=re.sub(r'<script type="application/ld\+json">\s*(.*?)\s*</script>',ld,s,count=1,flags=re.S)
        s=s.replace('· Gold Coast, QLD</p>',f'· Gold Coast, QLD · <time datetime="{d}">{nice(d)}</time></p>',1)
        return s
    rw(V2+f"blog-{slug}.html",b)
# 7 fifo location
rw(V2+"blog-fifo-ai.html",lambda s:s.replace("I drive underground trucks and loaders at a mine in North West Queensland.","I drive trucks and loaders underground."))
# 6 quick-fixes noindex: already 'noindex, follow' -> ensure
q=open(V2+"quick-fixes.html").read(); assert 'name="robots" content="noindex' in q
# 5 about page from privacy shell
p=open(V2+"privacy.html").read()
head,rest=p.split("<main>",1); foot=rest.split("</main>",1)[1]
head=head.replace("<title>Privacy policy | That AI Bloke</title>","<title>About That AI Bloke | Done-for-you setups for Aussie tradies</title>")
head=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="That AI Bloke is PJ Adami\'s done-for-you setup service for Aussie tradies: missed-call text-back, after-hours replies, quote follow-ups and review requests. Gold Coast based, 100% online.">',head)
head=head.replace("https://thataibloke.com/privacy.html","https://thataibloke.com/about")
head=head.replace('<link rel="stylesheet" href="/styles.css">','<meta property="og:title" content="About That AI Bloke">\n<link rel="stylesheet" href="/styles.css">\n<script type="application/ld+json">\n{"@context":"https://schema.org","@type":"AboutPage","url":"https://thataibloke.com/about","name":"About That AI Bloke","about":{"@type":"ProfessionalService","name":"That AI Bloke","url":"https://thataibloke.com/"}}\n</script>')
body='''<main>
<section class="legal"><div class="wrap" style="max-width:760px">
<img class="pj-photo" src="/assets/pj-adami.webp" alt="PJ Adami, That AI Bloke" width="240" height="240" loading="lazy">
<h1>About That AI Bloke</h1>
<p>That AI Bloke is a done-for-you setup service for Aussie tradies and small service businesses. I set up missed-call text-back, after-hours replies, quote follow-ups, invoice reminders and Google review requests in the phone, inbox and job app you already use, like ServiceM8, Tradify, Fergus, Gmail or Xero.</p>
<p>I'm PJ Adami. I'm based on the Gold Coast and work with tradies Australia-wide, all online. I work underground driving trucks and loaders, so I know what it's like to miss a call because you're flat out.</p>
<p>It's one fixed setup fee, live in 7 business days, and if it hasn't caught or chased at least one enquiry you'd otherwise have missed in the first 30 days, I refund the setup fee. You own everything, there's no lock-in, and Care is optional.</p>
<p class="note">That AI Bloke · Gold Coast, QLD · <a href="mailto:pj@thataibloke.com">pj@thataibloke.com</a> · ABN <ABN_REDACTED></p>
<p><a class="btn" href="https://calendar.app.google/4WCCZy7TttXJ6reEA">Book a free 15-min chat</a> &nbsp; <a class="btn alt" href="/#pricing">See pricing</a></p>
</div></section>
</main>'''
open(V2+"about.html","w").write(head+body+foot)
# _redirects
r=open(V2+"_redirects").read()
if "/about " not in r: open(V2+"_redirects","w").write(r.rstrip("\n")+"\n/about  /about.html  200\n")
# footer link (partials)
rw(SRC+"partials.py",lambda s:s.replace('<a href="/#pricing">Pricing</a> · <a href="/tools">','<a href="/about">About</a> · <a href="/#pricing">Pricing</a> · <a href="/tools">',1))
# 4 sitemap with lastmod
LM={"blog/"+k:v for k,v in DATES.items()}
sm=open(V2+"sitemap.xml").read()
if "/about<" not in sm: sm=sm.replace("</urlset>","<url><loc>https://thataibloke.com/about</loc></url>\n</urlset>")
def lm(m):
    path=m.group(1); d=LM.get(path,"2026-11-03")
    return f"<url><loc>https://thataibloke.com/{path}</loc><lastmod>{d}</lastmod></url>"
sm=re.sub(r'<url><loc>https://thataibloke.com/([^<]*)</loc>(?:<lastmod>[^<]*</lastmod>)?</url>',lm,sm)
assert "quick-fixes" not in sm
open(V2+"sitemap.xml","w").write(sm)
print("ok")
