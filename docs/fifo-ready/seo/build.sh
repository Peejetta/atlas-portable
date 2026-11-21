#!/bin/bash
# Rebuild the staged SEO site from the live source. Never deploys.
set -e
R=/workspace/fifo-ready; S=$R/site-seo-staged
rm -rf $S && cp -a $R/site-preview $S
python3 $R/seo/stage.py > $R/seo/research/stage-lengths.txt
cat >> $S/styles.css <<'CSS'

/* ---- SEO staging additions ---- */
/* second footer row linking the guide pages (fixes orphaned guides) */
.footer-links.footer-guides { margin-top: -6px; font-size: 14px; }
.footer-links.footer-guides::before { content: "Guides:"; color: var(--muted); opacity: 0.7; }
/* long-form guide pages */
.article-body { max-width: 780px; }
.article-body h1 { font-size: clamp(32px, 5vw, 52px); line-height: 1.05; margin: 8px 0 12px; }
.article-body h2 { font-size: clamp(24px, 3vw, 32px); margin: 40px 0 14px; }
.article-body ol { padding-left: 22px; margin: 0 0 16px; display: grid; gap: 8px; color: var(--text-body); }
.article-body .list-check { margin: 0 0 16px; }
.article-body .script-card { margin: 16px 0 20px; border-left: 4px solid var(--gold); }
.article-body .script-card p { margin: 0 0 10px; }
.article-body .article-byline { margin: 0 0 24px; }
.article-body .faq-item { margin-top: 8px; }
CSS
cd $R/seo/pages && python3 ring-the-agency.py && python3 tickets.py
GUIDES=$(python3 -c "import re;s=open('$R/seo/stage.py').read();print(re.search(r\"FOOT_GUIDES='''(.*?)'''\",s,re.S).group(1).rstrip())")
for f in how-to-actually-get-a-fifo-job.html what-tickets-do-you-need-for-mining.html; do
  python3 - "$f" "$GUIDES" <<'PY'
import sys;f,g=sys.argv[1],sys.argv[2];s=open(f).read().replace('__GUIDES__',g);open('/workspace/fifo-ready/site-seo-staged/'+f,'w').write(s)
PY
done
# old thin tickets page -> new full guide (301). Old file removed so the redirect fires.
rm -f $S/mining-tickets-worth-it.html
cat > $S/_redirects <<'RED'
# Staged by SEO pass 20 Oct 2026. Old thin tickets page replaced by the full guide.
/mining-tickets-worth-it       /what-tickets-do-you-need-for-mining  301
/mining-tickets-worth-it.html  /what-tickets-do-you-need-for-mining  301
RED
sed -i 's#href="/mining-tickets-worth-it"#href="/what-tickets-do-you-need-for-mining"#g; s#href=\x27/mining-tickets-worth-it\x27#href="/what-tickets-do-you-need-for-mining"#g' $S/*.html
# Contextual links into the new guides from the existing hub/how-to pages (link lines only)
python3 $R/seo/contextual_links.py
python3 $R/seo/sitemap.py
