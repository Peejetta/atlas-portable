Existing /blog/fifo-ai mentions paternity leave/newborn; PJ wants personal/family details out of public content - flag for cleanup.
New post workflow: python3 build.py <file>.md (from /workspace/funnel/site), then add an entry to blog.html, a line to _redirects, and a <url> to sitemap.xml, then deploy --prod.

## is-this-photo-real (built locally 30 Oct 2026, NOT deployed)
- Built: /workspace/funnel/site/blog-is-this-photo-real.html (GA4 G-SLDDQ552BK present; canonical/og:url = /blog/is-this-photo-real)
- Applied locally: blog.html listing (top of list), _redirects line, sitemap.xml <url>. Backup of the 3 files: /workspace/tmp/site-pre-photo-post-20261030.tgz
- Only step left after PJ's yes: netlify deploy --prod (site f6ae3fdb-6aa4-4f7e-adc6-bbb3b423244e) from /workspace/funnel/site
- Preview PNG not made: headless Chrome command rejected by safety check twice (classifier error), stopped per 2-attempt rule.

## 3 Nov 2026: publish dates
- build.py now writes datePublished/url/image into BlogPosting schema and a visible <time> in the byline. Put `date: YYYY-MM-DD` in the .md header (defaults to the build day).
- Dates come from Netlify deploy history (first prod deploy with the post, AEST): fifo-ai 18 Oct (6ad40585), one-line + prompt-rewrites 23 Oct (6adab17b), tradie-ai-prompts 24 Oct (6adb81ad), is-this-photo-real 30 Oct (6ae3fd30).
- Also add a <lastmod> to the sitemap <url> for new posts. Template head comes from blog-fifo-ai.html.
