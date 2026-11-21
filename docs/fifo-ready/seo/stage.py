import os,re,json,html
from bs4 import BeautifulSoup
D=os.environ.get('SEO_DIR','/workspace/fifo-ready/site-seo-staged')
ONLY=os.environ.get('SEO_ONLY')
BASE='https://getfifoready.com'
BRAND='Get FIFO Ready'
IMG=BASE+'/images/pj-founder-underground.jpg'
ORG_ID=BASE+'/#organization'; PJ_ID=BASE+'/about#pj-adami'; WEB_ID=BASE+'/#website'
REWRITE='https://buy.stripe.com/fZu8wQbTT4Ob8O2eyJa3u07'
TEARDOWN='https://buy.stripe.com/eVqdRabTTa8v8O28ala3u05'
KIT='https://buy.stripe.com/5kQcN6bTTbcz8O2cqBa3u08'

person={"@type":"Person","@id":PJ_ID,"name":"PJ Adami","alternateName":"Peter James Adami",
 "jobTitle":"Underground mine worker and Emergency Response Team member","image":IMG,
 "url":BASE+"/about","homeLocation":{"@type":"Place","name":"Queensland, Australia"},
 "knowsAbout":["FIFO jobs","Underground mining","Entry-level mining roles","Mining resumes","First aid and emergency response"],
 "worksFor":{"@id":ORG_ID}}
org={"@type":["Organization","ProfessionalService"],"@id":ORG_ID,"name":BRAND,"alternateName":"GetFIFOReady",
 "url":BASE+"/","logo":BASE+"/images/getfifoready-logo.png","image":IMG,
 "description":"FIFO and mining resume help for Australians trying to break into entry-level FIFO work, from PJ Adami, who works in an underground mine. Free bottleneck checker, $69 Resume Teardown, $199 FIFO Resume Rewrite and $349 FIFO Application Kit.",
 "founder":{"@id":PJ_ID},"areaServed":{"@type":"Country","name":"Australia"},
 "identifier":{"@type":"PropertyValue","propertyID":"ABN","value":"<ABN_REDACTED>"},
 "legalName":"Peter James Adami (trading as Get FIFO Ready)","priceRange":"$0 to $349 AUD",
 "contactPoint":{"@type":"ContactPoint","contactType":"customer service","email":"pj@thataibloke.com","areaServed":"AU","availableLanguage":"en-AU","url":BASE+"/contact"}}
website={"@type":"WebSite","@id":WEB_ID,"url":BASE+"/","name":BRAND,"alternateName":"GetFIFOReady","publisher":{"@id":ORG_ID},"inLanguage":"en-AU"}
def svc(name,price,desc,url,buy):
    return {"@type":"Service","@id":BASE+"/resume-rewrite#"+name.lower().replace(' ','-').replace('$',''),"name":name,"serviceType":"Resume writing","description":desc,
      "provider":{"@id":ORG_ID},"areaServed":{"@type":"Country","name":"Australia"},"url":url,
      "offers":{"@type":"Offer","price":str(price),"priceCurrency":"AUD","url":buy,"availability":"https://schema.org/InStock","seller":{"@id":ORG_ID}}}
services=[
 svc("Resume Teardown",69,"Your current resume marked up with plain-English notes for one realistic FIFO role, plus a ticket and licence reality check. PDF back within 3 business days.",BASE+"/pricing",TEARDOWN),
 svc("FIFO Resume Rewrite",199,"Your resume rewritten for one realistic FIFO pathway so your licences, tickets, location and roster availability get seen fast. Word and PDF, one round of changes, back within 5 business days.",BASE+"/resume-rewrite",REWRITE),
 svc("FIFO Application Kit",349,"Everything in the Rewrite plus a cover letter template, SEEK and LinkedIn summary, a target list built from 10 real ads and 6 honest interview examples. Back within 7 business days.",BASE+"/pricing",KIT)]

def crumbs(items):
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+u} for i,(n,u) in enumerate(items)]}
def article(path,headline,desc):
    return {"@type":"Article","headline":headline,"description":desc,"mainEntityOfPage":BASE+path,"author":{"@id":PJ_ID},"publisher":{"@id":ORG_ID},"image":IMG,"inLanguage":"en-AU"}
def faq_from(soup):
    out=[]
    for q in soup.select('.faq-question'):
        qt=q.get_text(' ',strip=True).rstrip('+').strip()
        a=q.find_next_sibling(class_='faq-answer')
        if a: out.append({"@type":"Question","name":qt,"acceptedAnswer":{"@type":"Answer","text":a.get_text(' ',strip=True)}})
    return {"@type":"FAQPage","mainEntity":out} if out else None

G='Guides'
# page: (path, title, desc, schema-kind, extra)
P={
'index.html':('/','FIFO Resume Help by an Underground Mine Worker | Get FIFO Ready',"Applied for FIFO jobs and heard nothing? PJ works in an underground mine and fixes FIFO resumes. $69 Teardown, $199 Rewrite, $349 Kit, plus a free checker.",'home',None),
'about.html':('/about','About PJ Adami, Underground Mine Worker | Get FIFO Ready',"Get FIFO Ready is run by PJ Adami, who works in an underground mine in Queensland and is on the Emergency Response Team. Worker-side FIFO help, not recruitment.",'about',None),
'application-tracker.html':('/application-tracker','Free FIFO Job Application Tracker | Get FIFO Ready',"Track your FIFO and mining job applications privately in your browser, note follow-up calls and export a CSV. Free, no sign-up.",'tool','Application Tracker'),
'contact.html':('/contact','Contact Get FIFO Ready | FIFO Resume Questions',"Questions before you pay? Contact Get FIFO Ready about the free checker, $69 Resume Teardown, $199 FIFO Resume Rewrite or $349 Application Kit.",'contact',None),
'explore-mining.html':('/explore-mining','Explore Australian Mining Careers and FIFO Roles | Get FIFO Ready',"Practical guides to Australian mining roles, mine regions, FIFO job-search links and a free private application tracker, from someone who works underground.",'hub','Explore Mining'),
'faq.html':('/faq','FIFO Jobs and Resume FAQ | Get FIFO Ready',"Straight answers on FIFO jobs with no experience, which tickets to get first, resumes, privacy and how Get FIFO Ready's paid resume help works.",'faq','FAQ'),
'fifo-entry-level-jobs-australia.html':('/fifo-entry-level-jobs-australia','Entry Level FIFO Jobs Australia: Realistic Roles | Get FIFO Ready',"Entry-level FIFO jobs in Australia: utility, camp, TA, shutdown labour and driller's offsider roles, what they ask for and how to target one properly.",'article','Entry level FIFO jobs in Australia'),
'fifo-jobs-no-experience.html':('/fifo-jobs-no-experience','FIFO Jobs With No Experience: Where to Start | Get FIFO Ready',"Trying to get a FIFO or mining job with no experience? Start with a realistic entry role, show your transferable proof and ring the agencies.",'article','FIFO jobs with no experience'),
'fifo-jobs-no-replies.html':('/fifo-jobs-no-replies','Applied for FIFO Jobs and Heard Nothing? | Get FIFO Ready',"Applied for FIFO or mining jobs and got no replies? Check your role targeting, resume top third, tickets and follow-up before spending more money.",'article','No replies to FIFO applications'),
'fifo-jobs.html':('/fifo-jobs','FIFO Jobs Australia: Job Search Links and Tips | Get FIFO Ready',"Where to look for current Australian FIFO and mining jobs, the role keywords to search and a free private tracker for your applications.",'hub','FIFO job search'),
'fifo-resume-no-experience.html':('/fifo-resume-no-experience','FIFO Resume With No Mining Experience | Get FIFO Ready',"How to write a FIFO resume with no mining experience: show safety, reliability, shift work, physical work, licences and one realistic target role.",'article','FIFO resume with no mining experience'),
'fifo-utility-jobs.html':('/fifo-utility-jobs','FIFO Utility Jobs With No Experience | Get FIFO Ready',"FIFO utility, camp and village roles can be a real way in. What they ask for and how to show your cleaning or hospo experience properly.",'article','FIFO utility jobs'),
'how-to-get-fifo-job-australia.html':('/how-to-get-fifo-job-australia','How to Get a FIFO Job With No Experience | Get FIFO Ready',"How to get a FIFO job in Australia with no mining experience: pick a realistic role, sort first aid and the basics, fix your resume and follow up.",'article','How to get a FIFO job in Australia'),
'interview-prep.html':('/interview-prep','FIFO Interview Questions and Prep | Get FIFO Ready',"Common FIFO and mining interview themes, honest safety and teamwork examples, roster readiness and practice prompts for Australian entry-level roles.",'article','FIFO interview prep'),
'mine-sites.html':('/mine-sites','Australian Mine Sites and Mining Regions | Get FIFO Ready',"Research Australian mining regions and learn which location, roster, mine type and job-ad details to check before you apply for FIFO work.",'hub','Mine sites'),
'mining-roles.html':('/mining-roles','Entry Level Mining Roles Explained | Get FIFO Ready',"Plain-English guides to Australian mining roles: what the work involves, conditions, common requirements and realistic ways in.",'hub','Mining roles'),
'mining-tickets-worth-it.html':('/mining-tickets-worth-it','Which Mining Tickets Do You Actually Need? | Get FIFO Ready',"Before buying mining tickets, check real job ads. First aid and CPR first, then only what your target role keeps asking for. Skip the course bundles.",'article','Mining tickets'),
'pricing.html':('/pricing','FIFO Resume Help Prices: $69, $199, $349 | Get FIFO Ready',"Free FIFO tools, plus paid help done by PJ: Resume Teardown $69, FIFO Resume Rewrite $199, FIFO Application Kit $349. AUD, no GST, Stripe checkout.",'pricing','Pricing'),
'privacy.html':('/privacy','Privacy Policy | Get FIFO Ready',None,'legal','Privacy'),
'refunds.html':('/refunds','Refunds, Revisions and Remedies | Get FIFO Ready',None,'legal','Refunds'),
'terms.html':('/terms','Terms of Service | Get FIFO Ready',None,'legal','Terms'),
'resume-builder.html':('/resume-builder','FIFO Resume Tips: Write a Mining-Ready Resume | Get FIFO Ready',"Free FIFO resume guidance: put your target role, licences and tickets up top, translate your experience into site language and never make anything up.",'article','FIFO resume tips'),
'resume-rewrite.html':('/resume-rewrite','FIFO Resume Rewrite, $199, by a Mine Worker | Get FIFO Ready',"Get your resume rewritten for one realistic FIFO or mining role by PJ, who works in an underground mine. $199 Rewrite, $69 Teardown or $349 Kit.",'service','Resume Rewrite'),
'role-fifo-utility.html':('/role-fifo-utility','FIFO Utility Worker Role Guide Australia | Get FIFO Ready',None,'role','FIFO Utility Worker'),
'role-nipper.html':('/role-nipper','Underground Nipper Role Guide Australia | Get FIFO Ready',None,'role','Underground Nipper'),
'role-underground-truck-operator.html':('/role-underground-truck-operator','Underground Truck Operator Role Guide | Get FIFO Ready',None,'role','Underground Haulage Truck Operator'),
'sample-review.html':('/sample-review','Sample FIFO Resume Teardown (Fictional Example) | Get FIFO Ready',"See a fictional sample of the $69 Resume Teardown: resume top-section notes, a ticket reality check and a 7-day plan, before you buy.",'sample','Sample Teardown'),
'underground-mining-jobs-no-experience.html':('/underground-mining-jobs-no-experience','Underground Mining Jobs With No Experience | Get FIFO Ready',"Want to work underground with no mining experience? Entry roles like nipper, what ads ask for, and resume tips from someone who works underground.",'article','Underground mining jobs with no experience'),
}
H1={'pricing.html':('<h1>Pricing</h1>','<h1>FIFO resume help pricing</h1>')}
FOOT_GUIDES='''    <div class="footer-links footer-guides">
      <a href="/how-to-actually-get-a-fifo-job">Ring the agency</a>
      <a href="/how-to-get-fifo-job-australia">How to get a FIFO job</a>
      <a href="/fifo-jobs-no-experience">FIFO jobs, no experience</a>
      <a href="/fifo-entry-level-jobs-australia">Entry-level FIFO jobs</a>
      <a href="/underground-mining-jobs-no-experience">Underground jobs, no experience</a>
      <a href="/fifo-resume-no-experience">FIFO resume, no experience</a>
      <a href="/fifo-jobs-no-replies">No replies?</a>
      <a href="/fifo-utility-jobs">FIFO utility jobs</a>
      <a href="/what-tickets-do-you-need-for-mining">Mining tickets</a>
      <a href="/pricing">Pricing</a>
    </div>
'''
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')
report=[]
for f,(path,title,desc,kind,crumb) in P.items():
    if ONLY and f!=ONLY: continue
    if not os.path.exists(os.path.join(D,f)): continue
    fp=os.path.join(D,f); src=open(fp).read(); orig=src
    soup=BeautifulSoup(src,'lxml')
    if desc is None:
        m=soup.find('meta',attrs={'name':'description'}); desc=m['content']
    url=BASE+path
    # strip old head seo tags
    src=re.sub(r'\s*<title>.*?</title>','',src,count=1,flags=re.S)
    src=re.sub(r'\s*<meta name="description"[^>]*>','',src)
    src=re.sub(r'\s*<meta property="og:[^>]*>','',src)
    src=re.sub(r'\s*<meta name="twitter:[^>]*>','',src)
    src=re.sub(r'\s*<link rel="canonical"[^>]*>','',src)
    src=re.sub(r'\s*<meta name="author" content="GetFIFOReady" />','',src)
    src=re.sub(r'\s*<script type="application/ld\+json">.*?</script>','',src,flags=re.S)
    ogtype='article' if kind in('article','role') else 'website'
    graph=[]
    if kind=='home':
        graph=[org,website,person]
        fq=faq_from(soup); graph.append(dict(fq,**{"@id":url+"#faq"}))
        graph+=services
    elif kind=='about':
        graph=[{"@type":"AboutPage","@id":url,"url":url,"name":title,"about":{"@id":PJ_ID},"isPartOf":{"@id":WEB_ID}},person,org,crumbs([('Home','/'),('About PJ','/about')])]
    elif kind=='faq':
        graph=[faq_from(soup),crumbs([('Home','/'),('FAQ','/faq')])]
    elif kind in('pricing','service'):
        graph=services[:]
        if kind=='service':
            fq=faq_from(soup)
            if fq: graph.append(fq)
        graph.append(crumbs([('Home','/'),(crumb,path)]))
    elif kind=='contact':
        graph=[{"@type":"ContactPage","url":url,"name":title,"about":{"@id":ORG_ID}},crumbs([('Home','/'),('Contact','/contact')])]
    elif kind=='article':
        h1=soup.find('h1').get_text(' ',strip=True)
        graph=[article(path,h1.rstrip('.'),desc),crumbs([('Home','/'),(G,'/explore-mining'),(crumb,path)])]
    elif kind=='role':
        h1=soup.find('h1').get_text(' ',strip=True)
        graph=[article(path,h1+' role guide',desc),crumbs([('Home','/'),('Mining roles','/mining-roles'),(crumb,path)])]
    elif kind in('hub','tool','sample','legal'):
        graph=[crumbs([('Home','/'),(crumb,path)])]
    ld=json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False,indent=1)
    block=f'''  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:type" content="{ogtype}" />
  <meta property="og:site_name" content="{BRAND}" />
  <meta property="og:locale" content="en_AU" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{IMG}" />
  <meta property="og:image:alt" content="PJ Adami underground in his mine gear" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(desc)}" />
  <meta name="twitter:image" content="{IMG}" />
  <script type="application/ld+json">
{ld}
  </script>
'''
    src=re.sub(r'(<meta name="viewport"[^>]*>\s*)',lambda m:m.group(1).rstrip()+'\n'+block,src,count=1)
    if f in H1: src=src.replace(*H1[f])
    # footer guides block (orphan fix)
    if 'footer-guides' not in src:
        src=re.sub(r'(<footer class="footer[^"]*">\s*<div class="wrap">\s*<div class="footer-links">.*?</div>)\s*',lambda m:m.group(1)+'\n'+FOOT_GUIDES,src,count=1,flags=re.S)
    open(fp,'w').write(src)
    report.append((f,len(title),len(desc)))
# 404 noindex
fp=os.path.join(D,'404.html'); s=open(fp).read()
if 'noindex' not in s: s=re.sub(r'(<meta name="viewport"[^>]*>)',r'\1\n  <meta name="robots" content="noindex" />',s,count=1); open(fp,'w').write(s)
for r in report: print(r, 'TITLE>65' if r[1]>65 else '', 'DESC>160' if r[2]>160 else '')
