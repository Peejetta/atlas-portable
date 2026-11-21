"""Apply offer-v2 copy to copies of affected site-preview pages. Writes to funnel-v2/site/. Never touches site-preview."""
import pathlib, sys
SRC = pathlib.Path('/workspace/fifo-ready/site-preview')
OUT = pathlib.Path('/workspace/fifo-ready/funnel-v2/site')
OUT.mkdir(parents=True, exist_ok=True)

REWRITE_LIS_OLD = """      <li>Your resume rewritten for one realistic FIFO pathway</li>
      <li>Top third built so your licences, tickets, location and roster availability get seen fast</li>
      <li>Your hospo, warehouse, farm, labouring or trade experience in site language, nothing made up</li>
      <li>Word and PDF, one round of changes</li>
      <li>Back within 5 business days</li>"""
REWRITE_LIS_NEW = """      <li>Your resume rewritten for one realistic entry-level role</li>
      <li>Top third built for a 10-second skim: role, tickets (First Aid and CPR up front), location and rosters</li>
      <li>Your truck, loader, agi, water cart, hospo, warehouse or farm experience in site language, nothing made up</li>
      <li><strong>Your agency call script and follow-up email, filled in for your role</strong></li>
      <li>Word and PDF, one round of changes within 14 days</li>
      <li>Back within 5 business days</li>"""
TEARDOWN_LIS_OLD = """      <li>Your current resume marked up with plain-English notes on what to change</li>
      <li>Aimed at one realistic FIFO role</li>
      <li>Ticket and licence reality check</li>
      <li>PDF back within 3 business days</li>"""
TEARDOWN_LIS_NEW = """      <li>Your current resume marked up with plain-English notes, aimed at one realistic FIFO role</li>
      <li>The 3 fixes to do first, plus example rewrites you can copy in</li>
      <li>Ticket and licence reality check from 10 current ads, so you don't buy courses you don't need</li>
      <li>PDF back within 3 business days</li>"""
KIT_LIS_OLD = """      <li>Everything in the Rewrite</li>
      <li>Cover letter template written for your pathway</li>"""
# Agency call list approved by PJ 21 Oct 2026 (t54u).
KIT_LIS_NEW = """      <li>Everything in the Rewrite, including your call script and follow-up email</li>
      <li>Agency call list: the recruitment and labour-hire agencies advertising your role in your area right now, from current ads, and who to ring first</li>
      <li>Cover letter template written for your pathway</li>"""
KIT_JSONLD_OLD = '"description": "Everything in the Rewrite plus a cover letter template, SEEK and LinkedIn summary, a target list built from 10 real ads and 6 honest interview examples. Back within 7 business days."'
KIT_JSONLD_NEW = '"description": "Everything in the Rewrite, plus an agency call list of who is advertising your role right now, a cover letter template, SEEK and LinkedIn summary, a target list built from 10 real ads and 6 honest interview examples. Back within 7 business days."'

SPOTLIGHT = """<p class="note text-center mt-2">Pay securely by card through Stripe. Prices in AUD, no GST (not registered). <a href="/refunds">Refund and revision policy</a>.</p>
<div class="card" style="max-width:760px;margin:22px auto 0;"><span class="eyebrow">Why the call script matters</span><p style="margin-top:8px;">Don't just mass-send resumes. Ring the recruitment agencies, talk to a real person, say you're keen, then send your resume straight after that call. That's how I got in. With the Rewrite and the Kit you get the script and the follow-up email with your details already in them.</p></div>"""
NOTE_OLD = """<p class="note text-center mt-2">Pay securely by card through Stripe. Prices in AUD, no GST (not registered). <a href="/refunds">Refund and revision policy</a>.</p>"""
FREE_CHECK_LINK = """<p class="note text-center mt-2">Not ready yet? <a href="/free-resume-check">Grab the free 10-second resume check</a> and see what someone skimming your resume looks for first.</p>"""

def apply(name, pairs):
    p = SRC / name
    s = p.read_text()
    for old, new, count in pairs:
        n = s.count(old)
        if n != count:
            sys.exit(f'{name}: expected {count} of {old[:70]!r}, found {n}')
        s = s.replace(old, new)
    (OUT / name).write_text(s)
    print('wrote', OUT / name)

common_cards = [
    (REWRITE_LIS_OLD, REWRITE_LIS_NEW, 1),
    (TEARDOWN_LIS_OLD, TEARDOWN_LIS_NEW, 1),
    (KIT_LIS_OLD, KIT_LIS_NEW, 1),
    (KIT_JSONLD_OLD, KIT_JSONLD_NEW, 1),
    (NOTE_OLD, SPOTLIGHT + "\n" + FREE_CHECK_LINK, 1),
]

# ---------- index.html ----------
apply('index.html', common_cards + [
    ("""<p class="lead">G'day, I'm PJ. I work in an underground mine. Entry-level mining isn't about having a trade or 20 tickets to get in, it's about showing you're safe, reliable and follow procedure. I'll rework your resume for one realistic FIFO role so that, plus your licences and real experience, gets seen fast. Nothing made up.</p>""",
     """<p class="lead">G'day, I'm PJ. I work in an underground mine. Entry-level mining isn't about having a trade or 20 tickets to get in, it's about showing you're safe, reliable, on time and follow procedure. I'll rewrite your resume for one realistic entry role so that, plus your licences and real experience, shows up in the first 10 seconds. Then you get the call script I'd use to ring the agencies. That's how I got in.</p>""", 1),
    ("""<p class="note hero-honest">I'm not a recruiter and nobody can promise you a job, me included. I just make sure your resume isn't what's holding you back.</p>""",
     """<p class="note hero-honest">Nobody can promise you a job, me included. I just make sure your resume isn't what's holding you back, and show you how to get it in front of a real person.</p>""", 1),
    ("adds a cover letter, SEEK and LinkedIn summary, a target list and interview examples.",
     "adds an agency call list, a cover letter, SEEK and LinkedIn summary, a target list and interview examples.", 1),
    ("""<p class="lead">Notes you can action yourself, a full rewrite, or the whole kit. I know what the job asks of you, and I'll make sure your resume shows it, without making anything up.</p>""",
     """<p class="lead">Most people should start with the Rewrite: it's done for you, and it comes with the agency call script. Just want notes? Get the Teardown. Going all in? Get the Kit. Nothing made up, ever.</p>""", 1),
])

# ---------- pricing.html ----------
apply('pricing.html', common_cards + [
    ("""<p class="lead">The checker, role guides, tracker and interview prep are free. If you'd rather have your resume done properly, here's what I offer.</p>""",
     """<p class="lead">Applied everywhere and heard nothing back? The Rewrite is where most people should start. It's done for you, built for a 10-second skim, and comes with the agency call script and follow-up email. The checker, role guides, tracker and the 10-second resume check stay free.</p>""", 1),
])

# ---------- resume-rewrite.html ----------
FAQ_NEW = """<div class="faq-item"><button class="faq-question" onclick="this.nextElementSibling.classList.toggle('open');this.querySelector('.faq-icon').classList.toggle('open')">Do I need a trade or a heap of tickets to get in? <span class="faq-icon">+</span></button><div class="faq-answer"><p>No. Entry-level mining isn't about having a trade or 20 tickets. Current First Aid with CPR is the one I'd tell everyone to get. Past that, sites want to see you're safe, you follow procedures, you turn up on time and you're reliable. A lot of sites train you for the role you get.</p></div></div><div class="faq-item"><button class="faq-question" onclick="this.nextElementSibling.classList.toggle('open');this.querySelector('.faq-icon').classList.toggle('open')">What's the agency call script? <span class="faq-icon">+</span></button><div class="faq-answer"><p>It's the exact words I'd use to ring a recruitment or labour-hire agency: who you are, the role, where you fly from, your tickets and when you can start. With the Rewrite and the Kit I fill it in with your details, and you also get the follow-up email to send straight after the call. Don't just mass-send resumes. Ring, talk to a real person, say you're keen, then send it. That's how I got in.</p></div></div><div class="faq-item"><button class="faq-question" onclick="this.nextElementSibling.classList.toggle('open');this.querySelector('.faq-icon').classList.toggle('open')">I've driven trucks, loaders, agis or water carts. Does that count? <span class="faq-icon">+</span></button><div class="faq-answer"><p>Yeah, a lot. That goes right up the top, with the licence, the machine and how long you've done it. Plenty of people have it buried on page 2 under "other work".</p></div></div>"""
FAQ_ANCHOR = """<div style="max-width:760px;margin:0 auto;"><div class="faq-item">"""
JSONLD_FAQ_ANCHOR = """   "mainEntity": [
    {
     "@type": "Question",
     "name": "I've got no mining experience. Is this still worth it?","""
JSONLD_FAQ_NEW = """   "mainEntity": [
    {
     "@type": "Question",
     "name": "Do I need a trade or a heap of tickets to get in?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "No. Entry-level mining isn't about having a trade or 20 tickets. Current First Aid with CPR is the one I'd tell everyone to get. Past that, sites want to see you're safe, you follow procedures, you turn up on time and you're reliable. A lot of sites train you for the role you get."
     }
    },
    {
     "@type": "Question",
     "name": "What's the agency call script?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "It's the exact words I'd use to ring a recruitment or labour-hire agency: who you are, the role, where you fly from, your tickets and when you can start. With the Rewrite and the Kit I fill it in with your details, and you also get the follow-up email to send straight after the call."
     }
    },
    {
     "@type": "Question",
     "name": "I've driven trucks, loaders, agis or water carts. Does that count?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "Yeah, a lot. That goes right up the top, with the licence, the machine and how long you've done it. Plenty of people have it buried on page 2 under \\"other work\\"."
     }
    },
    {
     "@type": "Question",
     "name": "I've got no mining experience. Is this still worth it?","""
apply('resume-rewrite.html', common_cards + [
    ("""<h1>Your FIFO resume, rewritten by someone who actually works underground</h1>
        <p class="lead">I'm PJ. I work in an underground mine and I'm on the Emergency Response Team. I'll rewrite your resume for one realistic FIFO role so your licences, tickets, shift work and real experience get seen fast. Nothing made up.</p>""",
     """<h1>Applied everywhere and heard nothing back? I'll rewrite your resume and show you how to get it read.</h1>
        <p class="lead">I'm PJ, I work in an underground mine. I'll rewrite your resume for one realistic entry-level role so your safety, reliability and real experience show up in the first 10 seconds. Then you get the exact call script and follow-up email I'd use to ring the agencies, because that's how I got in. $199 flat, back in 5 business days. Nothing made up.</p>""", 1),
    ("""<div class="trust-item"><div class="icon">📄</div><div class="label">Word and PDF<br>one round of changes</div></div>""",
     """<div class="trust-item"><div class="icon">📞</div><div class="label">Agency call script<br>and follow-up email included</div></div>""", 1),
    ("""<li>You've got real work experience (hospo, warehouse, farming, labouring, civil, trades, ADF, retail) but no idea how to make it read for site work</li>""",
     """<li>You've got real work experience (truck, loader, agi or water cart driving, hospo, warehouse, farming, labouring, civil, trades, ADF) but no idea how to make it read for site work</li>""", 1),
    ("""        <li>You want a job guarantee. Nobody honest can give you one.</li>
      </ul>""",
     """        <li>You want a job guarantee. Nobody honest can give you one.</li>
        <li>You just want to know what's wrong and fix it yourself. The $69 Teardown is the better fit.</li>
      </ul>""", 1),
    ("""<p class="lead">Every option is done by me, from your real experience, for one realistic FIFO pathway.</p>""",
     """<p class="lead">Every option is done by me, from your real experience, for one realistic FIFO pathway. Most people should start with the Rewrite.</p>""", 1),
    ("""<h2>Worker-side, not recruiter-side.</h2>""", """<h2>Worker-side, from someone on site.</h2>""", 1),
    ("""<p style="font-size:18px;line-height:1.6;">I'm not a recruiter, I don't have a secret contact list, and I won't pretend to speak for employers. What I do know""",
     """<p style="font-size:18px;line-height:1.6;">I work in an underground mine. I don't have a secret contact list, and I won't pretend to speak for employers. What I do know""", 1),
    ("""<li><strong>It lands in your inbox.</strong> Word and PDF, with a short note on what I changed and why.</li>""",
     """<li><strong>It lands in your inbox.</strong> Word and PDF, a short note on what I changed and why, plus your agency call script and follow-up email.</li>""", 1),
    ("""<li><strong>Ask for changes.</strong> One round of changes within 14 days. Then go apply.</li>""",
     """<li><strong>Ask for changes, then ring.</strong> One round of changes within 14 days. Then ring the agencies with your script and send your resume straight after each call.</li>""", 1),
    (FAQ_ANCHOR, """<div style="max-width:760px;margin:0 auto;">""" + FAQ_NEW + """<div class="faq-item">""", 1),
    (JSONLD_FAQ_ANCHOR, JSONLD_FAQ_NEW, 1),
    ('"description": "Your resume rewritten for one realistic FIFO pathway so your licences, tickets, location and roster availability get seen fast. Word and PDF, one round of changes, back within 5 business days."',
     '"description": "Your resume rewritten for one realistic FIFO pathway so your licences, tickets, location and roster availability get seen fast, plus your agency call script and follow-up email. Word and PDF, one round of changes, back within 5 business days."', 1),
    ('<a class="btn btn-secondary btn-lg" href="/#checker">Run the free checker first</a>',
     '<a class="btn btn-secondary btn-lg" href="/free-resume-check">Get the free 10-second check first</a>', 1),
])

# ---------- intake forms: two fields the call script needs ----------
EXTRA = """<div class="grid-2"><div><label>Closest airport you'd fly out of</label><input name="fly_from" placeholder="e.g. Brisbane" /><p class="help">For your agency call script.</p></div><div><label>When could you start?</label><input name="available_from" placeholder="e.g. straight away, or 1 Dec" /></div></div>
</fieldset>
<fieldset><legend>Your target</legend>"""
apply('thank-you-rewrite.html', [("""</fieldset>
<fieldset><legend>Your target</legend>""", EXTRA, 1)])
apply('thank-you-kit.html', [("""</fieldset>
<fieldset><legend>Your target</legend>""", EXTRA, 1),
    ("you'll get your resume (Word and PDF), cover letter template,",
     "you'll get your resume (Word and PDF), your agency call script and follow-up email, your agency call list, cover letter template,", 1)])

# ---------- Kit call list on other pages (approved 21 Oct) ----------
apply('faq.html', [("the $349 FIFO Application Kit, which adds a cover letter template, profile summary, target list and interview examples.",
    "the $349 FIFO Application Kit, which adds an agency call list, a cover letter template, profile summary, target list and interview examples.", 2)])
apply('terms.html', [("Everything in the FIFO Resume Rewrite, plus a cover letter template,",
    "Everything in the FIFO Resume Rewrite, plus a list of recruitment and labour-hire agencies advertising your target role (based on current job ads), a cover letter template,", 1)])
