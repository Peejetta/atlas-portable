# 26 Oct 2026: merge the 2 held guides + 301 + related lines onto CURRENT live source (site-preview == prod 6ad8bacb). Never deploys.
import os,re,shutil,subprocess
R='/workspace/fifo-ready'; P=R+'/site-preview'; S=R+'/site-seo-staged'; D=R+'/site-guides-deploy'
shutil.rmtree(D,ignore_errors=True); shutil.copytree(P,D)
NEW=['how-to-actually-get-a-fifo-job.html','what-tickets-do-you-need-for-mining.html']
for f in NEW: shutil.copy(f'{S}/{f}',f'{D}/{f}')
shutil.copy(S+'/_redirects',D+'/_redirects')
os.remove(D+'/mining-tickets-worth-it.html')
FC='<a class="btn btn-primary" href="/free-resume-check" data-cta="guide-free-check">Get the free resume check</a>'
for f in sorted(os.listdir(D)):
    if not f.endswith('.html'): continue
    p=f'{D}/{f}'; s=open(p).read(); o=s
    s=s.replace('href="/mining-tickets-worth-it"','href="/what-tickets-do-you-need-for-mining"').replace("href='/mining-tickets-worth-it'",'href="/what-tickets-do-you-need-for-mining"')
    if 'footer-guides' in s and 'href="/how-to-actually-get-a-fifo-job">Ring the agency' not in s:
        s=re.sub(r'(<div class="footer-links footer-guides">\n)(\s*)',r'\1\2<a href="/how-to-actually-get-a-fifo-job">Ring the agency</a>\n\2',s,count=1)
    if f in NEW:
        # align with the live free offer (21 Oct): free resume check replaces the old checker CTA
        s=s.replace('<a class="btn btn-primary" href="/#checker">Run the free checker</a>',FC)
        s=s.replace('Run the <a href="/#checker">free bottleneck checker</a> (about 3 minutes, runs in your browser)','Grab the <a href="/free-resume-check">free 10-second resume check</a>')
        s=s.replace('Start with the free checker to see what\'s most likely holding you back.','Start with the free 10-second resume check to see what someone skimming your resume looks for first.')
        s=s.replace('The free checker flags whether tickets are really your bottleneck or whether it\'s something else.','Start with the free 10-second resume check to see whether tickets are really what\'s holding you back.')
        s=s.replace("Here's what I did instead, and what I'd tell any mate trying to get a start.","I work in an underground mine, and here's what I did instead, and what I'd tell any mate trying to get a start.")
    if s!=o: open(p,'w').write(s)
# Related guides lines on 6 existing guides
src=open(R+'/seo/contextual_links.py').read().replace("S='/workspace/fifo-ready/site-seo-staged/'",f"S='{D}/'")
exec(src)
# Search Console verification, homepage only
p=D+'/index.html'; s=open(p).read()
tag='<meta name="google-site-verification" content="6pFd4A9A0KQjOwr0SEz6Lx1LS3VZeWPo2Xmoyb3tKOk" />'
if tag not in s: s=s.replace('<meta charset="utf-8" />','<meta charset="utf-8" />\n  '+tag,1) if '<meta charset="utf-8" />' in s else s.replace('</head>','  '+tag+'\n</head>',1)
open(p,'w').write(s)
# sitemap
env=dict(os.environ,SEO_DIR=D)
subprocess.run(['python3',R+'/seo/sitemap.py'],env=env,check=True)
sm=open(D+'/sitemap.xml').read().replace('2026-10-20','2026-10-26'); open(D+'/sitemap.xml','w').write(sm)
