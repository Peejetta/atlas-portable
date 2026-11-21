import re
G = "/workspace/ops/fiverr/gallery-2026-11-03/"
PP = "/workspace/ops/proof-pack/"
problems = []
def chk(label, text, lim):
    n = len(text)
    if n > lim: problems.append(f"{label}: {n} > {lim}")
    return n

gigs = []

# ---------------- GIG 1 ----------------
gigs.append(dict(
key="Gig 1: Sheets cleanup",
old_title="I will clean, fix and format your excel or google sheets data",
title="I will do excel data cleaning, google sheets cleanup and remove duplicates",
category="Keep: Data > Data Cleaning (no change)",
metadata=["Keep existing metadata selections as they are."],
tags=["data cleaning","excel","google sheets","remove duplicates","excel formulas"],
desc="""Messy Excel or Google Sheets data? Send it over and I'll hand back a clean sheet that sorts, filters and adds up properly.

G'day, I'm PJ. Duplicate customers, names in every format, dates that won't sort, numbers stuck as text, formulas throwing errors. That's the stuff I fix.

What you get:
- Duplicates removed and blanks flagged (I never make up data to fill gaps)
- Names, phones, dates and addresses in one format
- Text numbers and dates converted so your totals work
- Working formulas like SUMIFS and XLOOKUP on Standard and Premium
- A Change Log tab listing every change, plus row counts before and after
- Your original file left untouched

How I work: AI and scripts do the heavy lifting, then I check the results myself against your original. Rather no AI on your file? Tell me before you order and I'll do it by hand.

Excel, Google Sheets and CSV all fine. Not sure which package fits? Message me your row count and I'll tell you straight.""",
packages=[
 dict(tier="Basic",name="Quick tidy",d="Up to 500 rows. Duplicates removed, text and dates in one format, change log included.",price=15,days=2,rev=1,
      items="Items cleaned (rows field): 500 | Data correction: ticked | DeDuplication: ticked | Formatting: ticked"),
 dict(tier="Standard",name="Full cleanup",d="Up to 3,000 rows. Full cleanup plus up to 5 working formulas and a change log.",price=40,days=3,rev=2,
      items="Items cleaned (rows field): 3000 | Data correction: ticked | DeDuplication: ticked | Formatting: ticked"),
 dict(tier="Premium",name="Cleanup plus dashboard",d="Up to 10,000 rows. Full cleanup, formulas and a simple summary dashboard tab.",price=85,days=4,rev=3,
      items="Items cleaned (rows field): 10000 | Data correction: ticked | DeDuplication: ticked | Formatting: ticked"),
],
extras=["Extra fast delivery: Basic 1 day +A$10 | Standard 2 days +A$15 | Premium 2 days +A$25",
        "Custom extra (keep existing, rename if needed): Title 'Extra 1,000 rows', +A$10, +1 day",
        "Additional revision: +A$10, +1 day (add if offered)"],
faqs=[
 ("Do I need to give you access to my Google account?","No. Send me a copy of the file or share just that one sheet. I never need your password."),
 ("What if my data has gaps?","I flag blanks and anything that looks wrong so you can decide. I never make up data to fill a gap."),
 ("Will you change my original file?","No. Your original stays untouched. You get a cleaned copy with a Change Log tab showing every change."),
 ("Do you use AI?","AI and scripts help with the heavy lifting, then I check every result myself. If you'd rather no AI touches your file, tell me before you order."),
 ("Which package do I need?","Count your rows. Under 500 is Basic, up to 3,000 is Standard, and up to 10,000 with a dashboard is Premium. Bigger? Add the Extra 1,000 rows extra or message me."),
],
reqs="Keep the existing 7 requirement questions unchanged.",
gallery=[G+"g1-sheets-cover.png (slot 1, new cover)", G+"g1-sheets-changelog.png (slot 2, new)", PP+"spreadsheets/previews/gig-3-sales-dashboard.png (slot 3, keep existing)"],
pdfs=["Optional PDF 1: "+PP+"airtasker-safe/SAMPLE-customer-list-data-cleanup-airtasker-safe.pdf"],
))

# ---------------- GIG 2 ----------------
gigs.append(dict(
key="Gig 2: Social media posts",
old_title="I will write engaging social media posts for your small business",
title="I will write social media posts and instagram captions for your small business",
category="Keep: Writing & Translation > Social Media Copywriting, service type Social Media Posts & Captions (no change)",
metadata=["Platform: Facebook and Instagram (tick these two, untick others)", "Keep any other metadata as is."],
tags=["social media posts","instagram captions","facebook posts","caption writing","small business"],
desc="""Social media posts for your small business, written in your voice and ready to copy, paste and post.

G'day, I'm PJ. Posting on Facebook and Instagram is the job that always gets pushed to tomorrow when you're flat out. Tell me about your business and your customers, and I'll write the posts.

What you get:
- Captions that sound like you, not stiff marketing speak
- A hook in the first line so people stop scrolling
- A mix of tips, behind the scenes, offers and questions
- Hashtags that suit your area and industry
- Simple graphics on Standard and Premium, sized for Facebook and Instagram
- A 30 day posting plan on Premium

Great for tradies, cafes, salons, gyms, mobile services and any local business that knows it should post more.

How I work: AI speeds up the first draft, then I edit and finish every post myself. No fake reviews, no made up claims. Want zero AI? Tell me before you order.

You do the posting, so I never need your passwords. Not sure which package fits? Message me first.""",
packages=[
 dict(tier="Basic",name="Starter 5",d="5 captions in your voice with hashtags, ready to copy and paste. No graphics.",price=20,days=2,rev=1,
      items="Number of posts: 5 | Hashtags: ticked | Custom graphics: unticked | Content calendar: unticked"),
 dict(tier="Standard",name="Month 12",d="12 posts, 3 a week, with captions, hashtags and 6 simple graphics.",price=65,days=4,rev=2,
      items="Number of posts: 12 | Hashtags: ticked | Custom graphics: ticked | Content calendar: unticked"),
 dict(tier="Premium",name="Full month 20",d="20 posts, 20 simple graphics and a 30 day posting plan, ready to schedule.",price=140,days=6,rev=2,
      items="Number of posts: 20 | Hashtags: ticked | Custom graphics: ticked | Content calendar: ticked"),
],
extras=["Extra fast delivery: Basic 1 day +A$10 | Standard 2 days +A$20 | Premium 3 days +A$30",
        "Additional revision: +A$10, +1 day (add if offered)",
        "Custom extra: Title '5 more captions', +A$15, +1 day"],
faqs=[
 ("Do you post for me?","No, you post them yourself, so I never need your passwords or logins. Everything comes ready to copy and paste."),
 ("Will it sound like a robot wrote it?","No. I use AI for a first draft, then I rewrite and check every post so it sounds like you. Want zero AI? Tell me before you order."),
 ("What do you need from me?","Your business name, what you sell, your area, who your customers are, any offers coming up and a couple of posts you like the style of."),
 ("What are the graphics like?","Simple branded graphics with your colours and a short line of text, sized for Facebook and Instagram. Not full custom illustration."),
 ("Can you write for my industry?","Most local businesses, yes. Tradies, cafes, salons, gyms and mobile services all work well. If I can't do it justice, I'll tell you before you order."),
],
reqs="Keep the existing requirement questions unchanged.",
gallery=[G+"g2-social-cover.png (slot 1, new cover)", G+"g2-social-sample-caption.png (slot 2, new)", G+"g2-social-packages.png (slot 3, new)"],
pdfs=["Optional PDF 1: "+PP+"airtasker-safe/SAMPLE-small-business-social-posts-airtasker-safe.pdf"],
))

# ---------------- GIG 3 ----------------
gigs.append(dict(
key="Gig 3: FIFO resume",
old_title="I will write your fifo or mining resume and cover letter that gets noticed",
title="I will write your fifo or mining resume and cover letter, australian format",
category="Keep: Writing & Translation > Resume Writing (no change)",
metadata=["Keep existing metadata selections as they are."],
tags=["resume writing","mining resume","fifo resume","cover letter","australian resume"],
desc="""FIFO, mining and trade resumes written by a bloke who actually works FIFO underground.

G'day, I'm PJ. I drive trucks and loaders underground on a FIFO roster, so I know what site recruiters look for: tickets, licences, roster and safety, up front and easy to find.

Chasing your first FIFO role, switching sites, or your resume hasn't been touched in years? I'll make it clear and easy to read.

What you get:
- Your resume rewritten around the job you actually want
- Tickets, licences, inductions, plant and rosters listed properly
- Plain English, Australian layout, ATS friendly
- Word and PDF files you can edit later
- Cover letter on Standard, LinkedIn headline and About on Premium

How I work: AI helps with the first draft, then I check and finish every line myself. I only include tickets and experience you actually have. Want zero AI? Tell me before you order.

Nobody can honestly promise you the job. What I promise is a resume that's accurate and aimed at the right role.

Not mining? No dramas. Trades, transport and warehousing are all good.""",
packages=[
 dict(tier="Basic",name="Resume Refresh",d="Your resume rewritten and reformatted for one target role. Word and PDF files.",price=30,days=3,rev=1,
      items="Editable file: ticked | Edit and rewrite (if listed): ticked | Cover letter: unticked | LinkedIn profile: unticked"),
 dict(tier="Standard",name="FIFO Ready",d="Full resume rewrite plus a cover letter for the role you're chasing. Word and PDF.",price=60,days=3,rev=2,
      items="Editable file: ticked | Edit and rewrite (if listed): ticked | Cover letter: ticked | LinkedIn profile: unticked"),
 dict(tier="Premium",name="Full Kit",d="Resume, cover letter, plus your LinkedIn headline and About section rewritten.",price=95,days=4,rev=2,
      items="Editable file: ticked | Edit and rewrite (if listed): ticked | Cover letter: ticked | LinkedIn profile: ticked"),
],
extras=["Extra fast delivery: Basic 1 day +A$15 | Standard 2 days +A$20 | Premium 2 days +A$25",
        "Additional revision: +A$10, +1 day (add if offered)",
        "Custom extra: Title 'Extra cover letter for another job', +A$20, +1 day"],
faqs=[
 ("Will this get me a job?","Nobody can honestly promise that. I make sure your resume is accurate, easy to scan and aimed at the role you want, which gives you the best shot."),
 ("I've never worked in mining. Can you still help?","Yes. I'll pull out the skills and tickets that carry over from trades, transport, warehousing or driving and set them out for an entry level role."),
 ("What do you need from me?","Your current resume or job history, your tickets and licences, the role or site type you're chasing and the rosters you're happy to work."),
 ("Do you make anything up?","Never. I only list tickets, plant and experience you actually have. If something's missing I'll ask you."),
 ("Do you use AI?","AI helps with the first draft, then I check and finish every line myself. If you'd rather no AI, tell me before you order."),
],
reqs="Keep the existing requirement questions unchanged.",
gallery=[G+"g3-resume-cover.png (slot 1, new cover)", G+"g3-resume-before-after.png (slot 2, new)", "Slot 3: keep the existing image if it has no links or branding, otherwise leave empty"],
pdfs=["PDF 1: "+PP+"airtasker-safe/SAMPLE-fifo-underground-operator-resume-airtasker-safe.pdf",
      "PDF 2: "+PP+"airtasker-safe/SAMPLE-cover-letter-underground-loader-airtasker-safe.pdf"],
))

# ---------------- GIG 4 ----------------
gigs.append(dict(
key="Gig 4: LinkedIn",
old_title="I will rewrite and optimize your linkedin profile to get found",
title="I will do linkedin profile optimization and rewrite your headline and about",
category="Keep: Writing & Translation > LinkedIn Profiles, service type Profile Optimization and Enhancement (no change)",
metadata=["Language: change from 'Other' to English", "Keep any other metadata as is."],
tags=["linkedin profile","linkedin makeover","linkedin headline","linkedin about","linkedin summary"],
desc="""LinkedIn profile optimization in plain English, so recruiters and clients can actually find you.

G'day, I'm PJ. Most profiles have a headline that's just a job title and a blank About section. People search LinkedIn by keywords, so if yours aren't there, you don't show up.

I'll rewrite your profile so it says what you do, who you help and what you're after, and it still sounds like you.

What you get:
- A headline built on the words people search for
- An About section that reads like a person, not a robot
- Job entries rewritten to show what you did (Standard and Premium)
- A skills list matched to your target role
- Everything in a doc, ready to paste in about 10 minutes

Good for job seekers, career changers, tradies and FIFO workers, and small business owners.

How I work: AI helps me draft, then I check and finish every line myself. I never add jobs, qualifications or results you don't have. Prefer no AI? Tell me before you order.

I never need your password. You paste it in yourself.""",
packages=[
 dict(tier="Basic",name="Headline and About",d="New keyword headline and a rewritten About section, ready to paste.",price=20,days=2,rev=1,
      items="Headline and summary: ticked | Keyword optimization: ticked | Experience: unticked | Skills: unticked | Photo editing: unticked"),
 dict(tier="Standard",name="Full Rewrite",d="Headline, About, up to 3 job entries and a skills list matched to your target role.",price=55,days=3,rev=2,
      items="Headline and summary: ticked | Keyword optimization: ticked | Experience: ticked | Skills: ticked | Photo editing: unticked"),
 dict(tier="Premium",name="Rewrite plus Kickstart",d="Full rewrite, up to 6 jobs, a simple banner and 3 starter posts.",price=90,days=5,rev=2,
      items="Headline and summary: ticked | Keyword optimization: ticked | Experience: ticked | Skills: ticked | Photo editing: unticked (banner is covered in the package description)"),
],
extras=["Extra fast delivery: Basic 1 day +A$10 | Standard 2 days +A$15 | Premium 3 days +A$20",
        "Additional revision: +A$10, +1 day (add if offered)",
        "Custom extra: Title '3 more LinkedIn posts', +A$20, +1 day"],
faqs=[
 ("Do you need my LinkedIn login?","No. Send me your profile link or a PDF export and I'll deliver everything in a doc. You paste it in yourself."),
 ("Will this get me a job or clients?","I can't promise that. I make your profile clear and searchable so the right people can find you and understand what you offer."),
 ("Do you make anything up?","Never. I only use jobs, skills and results you actually have. If something's missing, I'll ask."),
 ("What do you need from me?","Your profile link or resume, the role or type of client you want, and anything you're proud of that isn't on there yet."),
 ("Do you use AI?","AI helps me draft, then I check and finish every line myself. If you'd rather no AI, tell me before you order."),
],
reqs="Keep the existing requirement questions unchanged.",
gallery=[G+"g4-linkedin-cover.png (slot 1, new cover)", G+"g4-linkedin-about-sample.png (slot 2, new)", G+"g4-linkedin-whats-included.png (slot 3, new)"],
pdfs=["Optional PDF 1: "+PP+"airtasker-safe/SAMPLE-linkedin-about-before-after-airtasker-safe.pdf"],
))

# ---------------- PROFILE ----------------
oneliner = "Resumes, LinkedIn, social posts and Sheets fixes"
about = ("G'day, I'm PJ from the Gold Coast. I work FIFO underground in mining, and on my days off I help people and small businesses "
         "with the jobs they keep putting off. I write resumes, cover letters and LinkedIn profiles, with FIFO and mining my strong suit. "
         "I write social posts for local businesses in their own voice. And I clean up messy Excel and Google Sheets. "
         "AI does the grunt work, I check every line, and I never make things up. Clear prices, quick replies, and samples in my portfolio.")
skills = ["Resume writing","Cover letter writing","LinkedIn profiles","Copywriting","Social media copy","Proofreading",
          "Content writing","Data cleaning","Microsoft Excel","Google Sheets","ChatGPT"]

out = []
A = out.append
A("# Fiverr rewrite pack for @peejetta, 3 Nov 2026\n")
A("Ready to paste, field by field. Do ALL edits for a gig in one save, then leave the gigs alone for 3 to 4 weeks. Do not change any category (it can't be changed after publish). Prices are A$ as entered in the seller's currency.\n")
A("## Before and after\n")
A("| Gig | Old title | Old Basic | New title | New Basic / Std / Prem |")
A("|---|---|---|---|---|")
oldp = {"Gig 1: Sheets cleanup":"A$15 (35/75)","Gig 2: Social media posts":"A$40 (95/165)","Gig 3: FIFO resume":"A$45 (75/110)","Gig 4: LinkedIn":"A$35 (65/95)"}
for g in gigs:
    p = g["packages"]
    A(f"| {g['key']} | {g['old_title']} | {oldp[g['key']]} | {g['title']} | A${p[0]['price']} / A${p[1]['price']} / A${p[2]['price']} |")
A("")
A("## Rationale\n")
A("Every gig is getting impressions but almost no clicks (10, 74, 74 and 131 impressions in 30 days, 1 click total), so the fix is the search result card: title, cover image and the Basic price shown on it. New titles lead with the exact phrases buyers type (excel data cleaning, social media posts, fifo resume, linkedin profile optimization), tags match those phrases, and every cover is a bold, readable 1280x769 image with labelled sample work instead of plain text. Basic prices drop to A$15 to A$30 so a new seller with no reviews is an easy first yes, while Standard and Premium keep the upsell room. Descriptions open with a keyword hook, stay honest (AI-assisted, checked by me, no guarantees, no passwords needed) and FAQs answer the doubts that stop first orders. The profile now covers all four gigs, adds skills and work history, and points buyers at the samples.\n")

for g in gigs:
    A(f"## {g['key']}\n")
    n = chk(g['key']+" title", g['title'], 80)
    if g['title'].startswith("I will "):
        A(f"Title (type after the prefilled 'I will'): {g['title'][7:]}")
    A(f"Title full length check: {n}/80 including 'I will '\n")
    for c in "&/\"+": 
        if c in g['title']: problems.append(g['key']+" title has "+c)
    A(f"Category: {g['category']}")
    for m in g['metadata']: A(f"Metadata: {m}")
    A("")
    for i,t in enumerate(g['tags'],1):
        chk(g['key']+" tag", t, 20)
        A(f"Tag {i}: {t}")
    A("")
    dn = chk(g['key']+" desc", g['desc'], 1200)
    A(f"Description ({dn}/1200 chars):\n```\n{g['desc']}\n```\n")
    for p in g['packages']:
        chk(g['key']+" pkg name "+p['tier'], p['name'], 35)
        chk(g['key']+" pkg desc "+p['tier'], p['d'], 100)
        A(f"### {p['tier']} package")
        A(f"{p['tier']} name: {p['name']}")
        A(f"{p['tier']} description: {p['d']}")
        A(f"{p['tier']} delivery: {p['days']} days")
        A(f"{p['tier']} revisions: {p['rev']}")
        A(f"{p['tier']} included items: {p['items']}")
        A(f"{p['tier']} price: A${p['price']}\n")
    A("### Extras")
    for e in g['extras']: A(f"Extra: {e}")
    A("")
    A("### FAQs (replace existing FAQs with these)")
    for i,(q,a) in enumerate(g['faqs'],1):
        chk(g['key']+f" faq{i}", a, 300)
        A(f"FAQ {i} question: {q}")
        A(f"FAQ {i} answer: {a}\n")
    A(f"Requirements: {g['reqs']}\n")
    A("### Gallery (upload in this order, replace old images)")
    for x in g['gallery']: A(f"Image: {x}")
    for x in g['pdfs']: A(f"PDF: {x}")
    A("")

A("## Profile\n")
A(f"One-liner / tagline ({chk('oneliner',oneliner,50)} chars): {oneliner}\n")
A(f"About ({chk('about',about,600)}/600 chars):\n```\n{about}\n```\n")
A("Skills (all at Intermediate, pick the closest match in Fiverr's list if the exact name isn't there):")
for i,s in enumerate(skills,1): A(f"Skill {i}: {s}")
A("")
A("### Work experience entry 1")
A("Title: Underground mining operator (FIFO)")
A("Company: Australian mining industry (FIFO)  [do NOT enter the employer or mine name; if the form insists on a real company, skip this entry]")
A("Location: Queensland, Australia")
A("Start date: ASK PJ (unknown)  |  Currently working here: ticked")
A("Description: Operate underground haul trucks and loaders on a FIFO roster. Daily pre-starts, hazard reporting and working to site procedures.\n")
A("### Work experience entry 2")
A("Title: Owner")
A("Company: That AI Bloke (sole trader)")
A("Location: Gold Coast, Australia")
A("Start date: ASK PJ (unknown, earliest box records are Oct 2026)  |  Currently working here: ticked")
A("Description: Resumes, LinkedIn profiles, social media posts, spreadsheet cleanups and simple AI setups for job seekers and small businesses.\n")
A("### Portfolio (all are SAMPLE work for a fictional person or business; use the airtasker-safe versions with no links)")
port = [
 ("Sample: FIFO underground operator resume", PP+"airtasker-safe/SAMPLE-fifo-underground-operator-resume-airtasker-safe.png"),
 ("Sample: Underground loader cover letter", PP+"airtasker-safe/SAMPLE-cover-letter-underground-loader-airtasker-safe.png"),
 ("Sample: LinkedIn About before and after", PP+"airtasker-safe/SAMPLE-linkedin-about-before-after-airtasker-safe.png"),
 ("Sample: Small business social posts", PP+"airtasker-safe/SAMPLE-small-business-social-posts-airtasker-safe.png"),
 ("Sample: Customer list data cleanup", PP+"airtasker-safe/SAMPLE-customer-list-data-cleanup-airtasker-safe.png"),
 ("Sample: Spreadsheet before and after", PP+"spreadsheets/previews/gig-1-before-after.png"),
 ("Sample: Sales summary dashboard", PP+"spreadsheets/previews/gig-3-sales-dashboard.png"),
]
for i,(t,f) in enumerate(port,1):
    A(f"Portfolio {i} title: {t}")
    A(f"Portfolio {i} file: {f}")
    A(f"Portfolio {i} description: Sample work with made-up details, showing the format and style you get.\n")
A("Do NOT upload: anything with thataibloke.com in the footer, the FIFO blog article link, the Upwork white paper or case study covers (client-adjacent work).\n")

txt = "\n".join(out)
for bad in ["\u2014","\u2013","South32","Cannington","Mount Isa","Hays","guarantee","100+","@","http","www.","WhatsApp","email me","phone"]:
    if bad.lower() in txt.lower(): problems.append("contains "+repr(bad))
open("/workspace/ops/fiverr/rewrite-2026-11-03.md","w").write(txt)
print("PROBLEMS:", problems)
for g in gigs: print(len(g['title']), len(g['desc']), g['title'])
print(len(oneliner), len(about))
