# thataibloke.com weekly SEO audit log

## 2026-11-06 (Fri) — baseline (first run)
Source checked: /workspace/funnel/site/ (local, all 16 .html pages, files dated up to 4 Nov) + live sitemap/robots via curl.

**Passing**
- One H1 on every page; viewport meta on every page; canonical on every page.
- robots.txt allows all and points to sitemap. All 14 sitemap URLs return 200 live.
- Internal links: no broken ones (/blog/* pretty URLs resolve via _redirects).
- Images: only alt-less image is the 32px header logo avatar (alt="", decorative next to brand text) — OK.
- noindex used intentionally on thanks, quick-fixes (hidden), demo-bot.

**Open issues (suggested fixes, not applied)**
1. demo-bot is noindex but listed in sitemap.xml -> remove it from sitemap (or drop noindex if it should rank).
2. Titles over ~60 chars: tools (78), is-this-photo-real (76), index (69), prompt-that-doesnt-need-rewrites (69). Short: blog (20), links (25), quick-fixes, demo-bot, privacy, thanks (fine for utility pages). Suggest: tools "Free tradie tools: missed-call cost calculator | That AI Bloke"; index "Missed-call text-back for Aussie tradies | That AI Bloke"; blog "AI tips for Aussie tradies and small business | That AI Bloke".
3. Meta descriptions out of 120-160 range: index 215, about 187 (will truncate); blog 88, free-prompts 72, privacy 52, links 23 (too thin). Main ones worth fixing: index, about, blog, free-prompts.
4. Canonical inconsistency: free-prompts canonical + sitemap use /free-prompts.html while /free redirect exists; privacy uses .html. Minor — pick one form.
5. Sitemap lastmod for demo-bot.html is 3 Nov but file changed 4 Nov (minor).

**Content gaps (Australian tradie search terms)**
- No dedicated page for "quote follow-up for tradies" (day 3 / day 7 chasing) — matches the approved $990 pitch.
- No page targeting "after-hours answering / missed calls for tradies Australia" cost comparison (casual admin vs automated text-back) — could reuse the tools calculator.

**Next run:** only re-check pages with mtime after 2026-11-06 plus sitemap sanity; note fixed/open status of items 1-5.

## 2026-11-06 — fixes applied (PJ approved)
- FIXED and checked live, deploy 6aecfe491e2fab313209c5f1:
  - Item 1: demo-bot removed from the sitemap (13 URLs), noindex kept.
  - Item 2: the 4 long titles (index, tools, photo post, prompt post) shortened.
  - Item 3: index and about descriptions shortened (154 and 157 characters).
- Still OPEN: blog, free-prompts, privacy and links descriptions; the blog title suggestion; item 4 (canonical form); item 5 (demo-bot lastmod, now moot since it's out of the sitemap); content gaps.
- Note: re-running blog/build.py would bring back the old post titles. See deploy-verification-2026-11-06.md.

## 2026-11-16 (Mon) weekly check
- Sitemap sanity: 19 URLs all 200 live. No page-level re-crawl (cheap run).
- Traffic: see content/traffic-notes.md. No Search Console data reachable, so no search terms.
- Still OPEN from 6 Nov: blog/free-prompts/privacy/links descriptions, blog title, canonical form, content gaps.
