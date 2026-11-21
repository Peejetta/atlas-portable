# helper to wrap article body in site chrome + head
import json,sys
BASE='https://getfifoready.com'; IMG=BASE+'/images/pj-founder-underground.jpg'
def page(slug,title,desc,h1,eyebrow,body,crumb,faqs=None):
    url=BASE+'/'+slug
    graph=[{"@type":"Article","headline":h1,"description":desc,"mainEntityOfPage":url,"author":{"@id":BASE+"/about#pj-adami"},"publisher":{"@id":BASE+"/#organization"},"image":IMG,"inLanguage":"en-AU"},
      {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"},{"@type":"ListItem","position":2,"name":"Guides","item":BASE+"/explore-mining"},{"@type":"ListItem","position":3,"name":crumb,"item":url}]}]
    if faqs: graph.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]})
    faqhtml=''
    if faqs:
        faqhtml='<h2>Quick answers</h2>\n'+'\n'.join(f'<div class="faq-item"><button class="faq-question" onclick="this.nextElementSibling.classList.toggle(\'open\');this.querySelector(\'.faq-icon\').classList.toggle(\'open\')">{q} <span class="faq-icon">+</span></button><div class="faq-answer"><p>{a}</p></div></div>' for q,a in faqs)
    e=lambda s:s.replace('&','&amp;').replace('"','&quot;')
    return f'''<!doctype html>
<html lang="en-AU">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Get FIFO Ready" />
  <meta property="og:locale" content="en_AU" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{IMG}" />
  <meta property="og:image:alt" content="PJ Adami underground in his mine gear" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(desc)}" />
  <meta name="twitter:image" content="{IMG}" />
  <script type="application/ld+json">
{json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False,indent=1)}
  </script>
  <meta name="theme-color" content="#0a0e14" />
  <link rel="stylesheet" href="/styles.css" />
  <link rel="icon" href="/images/favicon.png" />
<!-- GetFIFOReady analytics and Google Consent Mode -->
<script src="/analytics.js"></script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-W69L708R3F"></script>
</head>
<body>
<header class="wrap">
  <nav class="nav">
    <a class="brand" href="/"><img src="/images/getfifoready-logo.png" alt="GetFIFOReady logo" style="width:40px;height:40px;border-radius:12px;object-fit:cover;" /><span>GetFIFOReady</span></a>
    <button class="nav-toggle" onclick="document.querySelector('.nav-links').classList.toggle('open')" aria-label="Toggle menu">☰</button>
    <div class="nav-links">
      <a class="nav-link" href="/explore-mining">Explore Mining</a>
      <a class="nav-link" href="/">Home</a>
      <a class="nav-link" href="/about">About</a>
      <a class="nav-link" href="/resume-rewrite">Resume Rewrite</a>
      <a class="nav-link" href="/faq">FAQ</a>
      <a class="nav-link nav-cta" href="/#checker">Start Free Check</a>
    </div>
  </nav>
</header>
<main class="wrap article-body" style="padding:48px 0 32px;">
  <nav class="note" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/explore-mining">Guides</a> / {crumb}</nav>
  <span class="eyebrow">{eyebrow}</span>
  <h1>{h1}</h1>
  <p class="note article-byline"><img src="/images/pj-founder-underground.jpg" alt="PJ Adami" width="40" height="40" style="border-radius:50%;vertical-align:middle;margin-right:8px;object-fit:cover;" />By <a href="/about">PJ Adami</a>, underground mine worker and ERT member, Queensland</p>
{body}
{faqhtml}
</main>
<footer class="footer">
  <div class="wrap">
    <div class="footer-links">
      <a href="/">Home</a>
      <a href="/about">About</a>
      <a href="/resume-rewrite">Resume Rewrite</a>
      <a href="/faq">FAQ</a>
      <a href="/contact">Contact</a>
      <a href="/privacy">Privacy</a>
      <a href="/terms">Terms</a>
      <a href="/refunds">Refunds</a>
    </div>
__GUIDES__
    <p class="footer-disclaimer">GetFIFOReady is practical worker-side guidance, not recruiting, HR, migration, legal, financial, training or job-placement advice. No job outcomes are guaranteed. Independent and not affiliated with or endorsed by any employer or mining company. Get FIFO Ready is a registered business name of Peter James Adami, ABN <ABN_REDACTED>.</p>
  </div>
</footer>
</body>
</html>
'''
