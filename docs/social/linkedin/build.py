import re
H=[
"I help tradies and small business owners get their time back and make more money with AI systems | Gold Coast | That AI Bloke",
"AI and admin help for Gold Coast tradies and small businesses | Spreadsheet tidy-ups, simple AI setups, resumes, LinkedIn | That AI Bloke",
"Less admin, more time on the tools | Simple AI setups and spreadsheet fixes for SEQ tradies and small businesses | Founder, That AI Bloke",
]
ABOUT="""I help tradies and small business owners get their time back and make more money by putting simple AI systems into the way they already work.

Most owners don't need "an AI strategy". They need the quote written without losing their evening, the customer spreadsheet that actually makes sense, and the follow-up that gets sent instead of forgotten.

That's the stuff I sort out. Small, practical jobs with a fixed price, done online, so there's no big project and no sales pitch.

What I do:
→ Spreadsheet tidy-ups: duplicates gone, columns fixed, names and dates consistent, simple totals and filters
→ Simple AI setups: quote drafts from a voice note, enquiry reply templates, follow-up reminders
→ Resumes, cover letters and LinkedIn About rewrites for people chasing a new role

You stay in control. You own every account, nothing goes to a customer without your OK, and I keep customer details out of public AI tools.

I'm a sole trader based on the Gold Coast, working with businesses around SEQ and Australia-wide. I also post plain-English AI tips on X as @thataibloke.

If you've got a messy sheet or a bit of admin that bugs you, flick me a message. Current fixed prices:
Spreadsheet tidy-up A$49
Cover letter A$39
LinkedIn About rewrite A$59
Resume refresh A$79
Simple AI setups quoted upfront

thataibloke.com"""
NOTES=[
("Local owner (shared area)","G'day [Name], I'm PJ, a Gold Coast sole trader helping small businesses with admin and simple AI. Always keen to connect with locals in [suburb/industry]. Cheers"),
("Tradie","G'day [Name], saw your work at [business]. I help tradies cut down the quoting and paperwork side with simple AI. Keen to connect with more SEQ tradies. Cheers, PJ"),
("Bookkeeper","Hi [Name], I help small businesses tidy up messy spreadsheets and admin, so we probably see the same clients' headaches. Keen to connect and swap notes. Cheers, PJ"),
("Chamber / network","G'day [Name], I'm a Gold Coast sole trader (That AI Bloke). Keen to follow what [network] is doing for local small businesses and connect with members. Cheers, PJ"),
]
WELCOME="""Cheers for connecting [Name]. No pitch, promise. I post short AI and spreadsheet tips for small businesses a couple of times a week, so hopefully a few are handy for [business]. What's the admin job that eats most of your week?"""
P1="""I've started something on the Gold Coast.

It's called That AI Bloke, and it's for the admin that eats your evenings.

I'm PJ. I help tradies and small business owners spend less time on paperwork using simple AI and a bit of spreadsheet sense.

Nothing fancy. Small jobs like:
→ tidying a messy customer or job spreadsheet
→ turning a voice note into a quote draft
→ setting up reply templates so enquiries get answered faster
→ resumes and LinkedIn profiles for people chasing a new role

Fixed price, done online, and you sign off on everything before it goes anywhere.

I'll be posting practical AI and spreadsheet tips here a few times a week. Plain English, no hype.

If you run a small business, what's the one admin job you'd hand over tomorrow?"""
P2="""Your customer spreadsheet probably has the same person in it three times.

Here's a 10 minute clean-up that works in Excel or Google Sheets.

1. Make a copy first. Always.
2. Click the top row and freeze it (View > Freeze) so your headings stay put.
3. Turn on filters (Data > Create a filter in Sheets, Data > Filter in Excel). Sort by name and the doubles jump out.
4. Remove exact duplicates. Sheets: Data > Data cleanup > Remove duplicates. Excel: Data > Remove Duplicates.
5. Fix stray spaces with =TRIM(A2) in a spare column, then paste the results back as values.

Stuck on a formula? Paste your column headings and a few made-up example rows into ChatGPT or Claude and ask:

"Here are my spreadsheet columns and sample rows. Write me a formula that [what you want]. Explain it like I'm new to spreadsheets."

Use fake names in the example rows. Real customer details stay out of public AI tools.

What's the messiest sheet in your business right now?"""
P3="""Writing quotes at night is a choice. Here's the 5 minute version.

Do it from the car, straight after the site visit.

1. Record a voice note on your phone. Ramble through the job: scope, materials, hours, anything that could go sideways.
2. Grab the transcript (most phones and voice note apps can do this now).
3. Paste it into ChatGPT, Claude or Gemini with this:

"Turn my notes into a clear, friendly quote. Headings: Scope, Included, Not included, Price, Timeframe, Next steps. Australian English. Leave [PRICE] where I haven't given a number. Don't add anything I didn't say."

4. Check it, add your price, drop it into your quoting app or template, send.

Two rules:
→ Swap the customer's name and address for "the customer" before you paste.
→ You read every line before it goes out. AI is quick, not perfect.

Would this save you time, or do you already have quoting sorted?"""
import json
def chk(name,t,lim):
    bad=[c for c in t if c in "\u2014\u2013"]
    tags=len(re.findall(r'(?<!\w)#\w',t))
    print(f"{name}: {len(t)} chars (limit {lim}) {'OK' if len(t)<=lim else 'OVER'} dashes={len(bad)} hashtags={tags} excl={t.count('!')}")
for i,h in enumerate(H,1): chk(f"H{i}",h,220)
chk("About",ABOUT,1800); print("About >=1200:",len(ABOUT)>=1200)
for n,t in NOTES: chk("Note "+n,t,200)
chk("Welcome DM",WELCOME,300)
for i,p in enumerate([P1,P2,P3],1): chk(f"Post{i}",p,1300)
json.dump(dict(H=H,ABOUT=ABOUT,NOTES=NOTES,WELCOME=WELCOME,P=[P1,P2,P3]),open("drafts.json","w"))
