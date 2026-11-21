import re
S='/workspace/fifo-ready/site-seo-staged/'
LINE='<p class="note" style="margin-top:20px;">Related guides: <a href="/how-to-actually-get-a-fifo-job">how to actually get a FIFO job: ring the agency</a> · <a href="/what-tickets-do-you-need-for-mining">what tickets you need for mining</a></p>\n'
for f in ['how-to-get-fifo-job-australia.html','fifo-jobs-no-experience.html','fifo-jobs-no-replies.html','fifo-entry-level-jobs-australia.html','underground-mining-jobs-no-experience.html','fifo-resume-no-experience.html']:
    s=open(S+f).read()
    if 'Related guides:' in s: continue
    # insert just before the closing </section> that precedes the footer
    i=s.rfind('</section>',0,s.find('<footer'))
    if i<0: print('skip',f); continue
    s=s[:i]+LINE+s[i:]; open(S+f,'w').write(s); print('linked',f)
