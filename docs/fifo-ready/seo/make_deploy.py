# Build site-seo-deploy: staged SEO fixes with the 2 new guides held back. Never deploys.
import os,re,shutil,subprocess
R='/workspace/fifo-ready'; S=R+'/site-seo-staged'; D=R+'/site-seo-deploy'
shutil.rmtree(D,ignore_errors=True); shutil.copytree(S,D)
for f in ['how-to-actually-get-a-fifo-job.html','what-tickets-do-you-need-for-mining.html','_redirects']:
    p=os.path.join(D,f)
    if os.path.exists(p): os.remove(p)
shutil.copy(R+'/site-preview/mining-tickets-worth-it.html',D+'/mining-tickets-worth-it.html')
env=dict(os.environ,SEO_DIR=D,SEO_ONLY='mining-tickets-worth-it.html')
subprocess.run(['python3',R+'/seo/stage.py'],env=env,check=True,stdout=subprocess.DEVNULL)
for f in os.listdir(D):
    if not f.endswith('.html'): continue
    p=os.path.join(D,f); s=open(p).read(); o=s
    s=re.sub(r'\n?\s*<a href="/how-to-actually-get-a-fifo-job">Ring the agency</a>','',s)
    s=s.replace('href="/what-tickets-do-you-need-for-mining"','href="/mining-tickets-worth-it"')
    s=re.sub(r'<p class="note" style="margin-top:20px;">Related guides:.*?</p>\n','',s)
    if s!=o: open(p,'w').write(s)
subprocess.run(['python3',R+'/seo/sitemap.py'],env=env,check=True)
