import re, sys, pathlib
D = pathlib.Path('/workspace/fifo-ready/site-rewrite-staged')
def edit(fn, old, new, count=1):
    p = D/fn; t = p.read_text(encoding='utf-8')
    n = t.count(old)
    if n != count: sys.exit(f'{fn}: expected {count} got {n} for: {old[:70]}')
    p.write_text(t.replace(old, new), encoding='utf-8')

OLD_B = """      <li>Your resume rewritten for one realistic entry-level role</li>
      <li>Top third built for a 10-second skim: role, tickets (First Aid and CPR up front), location and rosters</li>
      <li>Your truck, loader, agi, water cart, hospo, warehouse or farm experience in site language, nothing made up</li>
      <li><strong>Your agency call script and follow-up email, filled in for your role</strong></li>
      <li>Word and PDF, one round of changes within 14 days</li>
      <li>Back within 5 business days</li>"""
NEW_B = """      <li>Your resume rewritten for one realistic entry-level role, built off 3 real job ads you'd actually apply for</li>
      <li>Skills map: what those ads ask for, matched to what you've really done, with any gaps marked straight and whether they matter at entry level</li>
      <li>Your truck, loader, agi, water cart, hospo, warehouse or farm experience rewritten line by line: what you did and how it went, using only your real numbers. Nothing made up</li>
      <li>Top third built for a 10-second skim: role, tickets (First Aid and CPR up front), location and rosters</li>
      <li><strong>Your agency call script and follow-up email, filled in for your role</strong></li>
      <li>If I'm missing something I ask you once, I don't guess. Then Word and PDF, plus one round of changes within 14 days</li>
      <li>Back within 5 business days</li>"""
for fn in ('resume-rewrite.html', 'pricing.html', 'index.html'):
    edit(fn, OLD_B, NEW_B)

OLD_LD = "Your resume rewritten for one realistic FIFO pathway so your licences, tickets, location and roster availability get seen fast, plus your agency call script and follow-up email. Word and PDF, one round of changes, back within 5 business days."
NEW_LD = "Your resume rewritten for one realistic FIFO pathway, built off 3 real job ads: a skills map of what the ads ask for against your real experience, gaps marked honestly, every line rewritten using only your real numbers, plus your agency call script and follow-up email. Word and PDF, one round of changes, back within 5 business days."
edit('resume-rewrite.html', OLD_LD, NEW_LD)
OLD_LD2 = "Your resume rewritten for one realistic FIFO pathway so your licences, tickets, location and roster availability get seen fast. Word and PDF, one round of changes, back within 5 business days."
NEW_LD2 = "Your resume rewritten for one realistic FIFO pathway, built off 3 real job ads: a skills map against your real experience, gaps marked honestly, every line rewritten using only your real numbers. Word and PDF, one round of changes, back within 5 business days."
for fn in ('pricing.html', 'index.html'):
    edit(fn, OLD_LD2, NEW_LD2)

# How it works (resume-rewrite.html)
edit('resume-rewrite.html',
 "Upload your resume (or tell me about your work if you haven't got one), your tickets and the roles you're thinking about. About 10 minutes.",
 "Upload your resume (or tell me about your work if you haven't got one), your tickets, the roles you're thinking about, up to 3 job ads you'd apply for and your real wins at work. About 15 minutes.")
edit('resume-rewrite.html',
 "<li><strong>I get to work.</strong> If something's unclear I'll email you one round of questions. The clock pauses until you reply.</li>",
 "<li><strong>I get to work.</strong> I match what your ads ask for against what you've actually done. Anything I'm not sure about, I ask you in one email instead of guessing. The clock pauses until you reply, and it doesn't use up your round of changes.</li>")

# FAQ: new question, HTML + JSON-LD
QA_Q = "What if you don't know something about my work?"
QA_A = "I ask you. Before your final resume, I send one email with every question I've got, like how many hours a week you did, when a ticket expires, or what machine it was. The clock pauses until you reply, and it doesn't use up your round of changes. I won't guess a number, a date or a ticket, and anything I can't back up comes out."
edit('faq.html', """    {
     "@type": "Question",
     "name": "How long do the paid options take?",""", """    {
     "@type": "Question",
     "name": "%s",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "%s"
     }
    },
    {
     "@type": "Question",
     "name": "How long do the paid options take?",""" % (QA_Q, QA_A))
edit('faq.html', """    <div class="faq-item">
      <button class="faq-question" onclick="this.nextElementSibling.classList.toggle('open');this.querySelector('.faq-icon').classList.toggle('open')">
        How long do the paid options take?""", """    <div class="faq-item">
      <button class="faq-question" onclick="this.nextElementSibling.classList.toggle('open');this.querySelector('.faq-icon').classList.toggle('open')">
        %s <span class="faq-icon">+</span>
      </button>
      <div class="faq-answer">
        <p>%s</p>
      </div>
    </div>
    <div class="faq-item">
      <button class="faq-question" onclick="this.nextElementSibling.classList.toggle('open');this.querySelector('.faq-icon').classList.toggle('open')">
        How long do the paid options take?""" % (QA_Q, QA_A))

# Terms
edit('terms.html',
 "<p><strong>FIFO Resume Rewrite, $199.</strong> Your resume rewritten for one realistic FIFO pathway, delivered in Word and PDF within 5 business days of receiving your completed intake form. Includes one round of changes.</p>",
 "<p><strong>FIFO Resume Rewrite, $199.</strong> Your resume rewritten for one realistic FIFO pathway, based on up to 3 job ads you provide (or that Get FIFO Ready selects if you provide fewer) and only the information you supply. Includes a skills map against those ads, a list of gaps, and one round of clarifying questions before the final version. Delivered in Word and PDF within 5 business days of receiving your completed intake form. Includes one round of changes.</p>")
edit('terms.html',
 "If information is missing or a clarification is needed, the clock pauses until you reply.",
 "If information is missing or a clarification is needed, the clock pauses until you reply. Clarifying questions are sent in one email and do not count as your round of changes. Nothing is added to your resume that you have not told us, and anything that cannot be confirmed is left out.")

# Intake forms
OLD_AD = """<div><label>Anything specific? Paste a link to an ad you'd love to get, or describe it</label><textarea name="target_ad"></textarea></div>"""
NEW_AD = """<div><label>Job ad 1: paste a link to a current ad you'd actually apply for, or paste the ad text</label><textarea name="target_ad"></textarea><p class="help">Up to 3 ads for the same type of role works best (SEEK, Indeed, agency or company sites). I match your resume to what they ask for. Can't find 3? Send what you've got and I'll find the rest.</p></div>
<div><label>Job ad 2 (link or ad text)</label><textarea name="target_ad_2"></textarea></div>
<div><label>Job ad 3 (link or ad text)</label><textarea name="target_ad_3"></textarea></div>"""
OLD_WH = """<p class="help">Role, type of workplace (you can leave the company name out), dates, and what you actually did day to day.</p></div>"""
NEW_WH = """<p class="help">Role, type of workplace (you can leave the company name out), start and finish month and year, and what you actually did day to day.</p></div>
<div><label>Your real wins at work</label><textarea name="accomplishments"></textarea><p class="help">What are you proud of? Numbers are gold, but only ones you know are true. e.g. hours or shifts a week, time with no incidents, loads or kms, crew size, years of early starts, training new starters, trusted with keys, picked for overtime. If you're not sure of a number, leave it out and I'll ask.</p></div>
<div><label>Machines and vehicles you've operated</label><textarea name="machines_operated"></textarea><p class="help">Truck, loader, agi, water cart, forklift, excavator, tractor, anything. Say what licence, ticket or VOC covered it, if any.</p></div>"""
for fn in ('thank-you-rewrite.html', 'thank-you-kit.html'):
    edit(fn, OLD_AD, NEW_AD)
    edit(fn, OLD_WH, NEW_WH)
edit('thank-you-rewrite.html', "fill in the form below so I can get started. About 10 minutes.", "fill in the form below so I can get started. About 15 minutes.")
edit('thank-you-rewrite.html', "I'll go through everything and email you once if I need to clear anything up.", "I'll match your job ads against your experience and email you once with any questions, so I never have to guess. That email doesn't use up your round of changes.")
edit('thank-you-kit.html', "I'll email you once if I need anything cleared up.", "I'll email you once with any questions, so I never have to guess. That email doesn't use up your round of changes.")
edit('terms.html', "Last updated 17 October 2026", "Last updated 31 October 2026")
