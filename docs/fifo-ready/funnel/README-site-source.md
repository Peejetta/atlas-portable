# thataibloke.com — site source

- **Source for future edits:** /workspace/funnel/redesign-src-v2 (build it, then the output goes to /workspace/funnel/site-v2).
- **Live deploy folder:** /workspace/funnel/site (keep its .netlify/ folder; don't copy any .netlify from build output).
- **Deploy (only after PJ approves):** `cd /workspace/funnel/site && netlify deploy --prod --dir . --site f6ae3fdb-6aa4-4f7e-adc6-bbb3b423244e`
- **Backups:** site-backup-2026-11-01 (before the redesign), site-backup-2026-11-02 (before the v2 copy).

## History
- 2026-11-02 08:2x AEST: v2 home copy ("Every caller hears back in 60 seconds") deployed, deploy 6ae7bba3e08eaa8355fc4d9d. PJ approved it.
- 2026-11-03 ~20:24 AEST: AI-visibility fixes deployed, deploy 6ae9b66a64fdc279a23e6fb2 (PJ approved). /about page, FAQPage + fuller ProfessionalService schema (in redesign-src-v2/index.tpl.html), blog dates, sitemap lastmod, /links pricing fix, FIFO post location removed, About link in footer (partials.py). Edit script: ops/apply-2026-11-03.py. Backup: site-backup-2026-11-03. Note: a no-change deploy 6ae9b6572afbdd8b66b856b3 went out just before it (sync step failed, same content as before).
- Blog posts: /workspace/thataibloke/blog/build.py writes straight into /site (not site-v2). After using it, copy the new post into site-v2 too.
