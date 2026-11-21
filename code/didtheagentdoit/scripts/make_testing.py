"""Generates testing/ files: prompts, scoring sheet, seeded inbox, meeting thread.
Prompts come from data/tasks.json so the site and the test kit never drift."""
import json, csv, pathlib, email.utils, datetime
from email.message import EmailMessage
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / "testing"; TD = T / "test-data"
tasks = json.loads((ROOT / "data/tasks.json").read_text())
results = json.loads((ROOT / "data/results.json").read_text())
rnd = results["rounds"][0]
AEST = datetime.timezone(datetime.timedelta(hours=10))
AEDT = datetime.timezone(datetime.timedelta(hours=11))
TEST_ADDR = "dtadi.test.inbox@gmail.com"  # dedicated test Gmail (created Oct 2026)

# ---- prompts.md
out = ["# Round 1 test prompts (word for word)", "",
       "Generated from `data/tasks.json` by `scripts/make_testing.py`. Do not edit here; edit tasks.json and regenerate.", "",
       "Paste each prompt exactly as written, in a fresh session, logged in to the shared test accounts, from the Gold Coast (AU location/VPN off).", ""]
for t in tasks:
    out += [f"## Task {t['id']}: {t['short']}", "", "```text", t["prompt"], "```", "",
            f"- **Stop point:** {t['stop']}", f"- **Pass:** {t['pass']}", f"- **Partial:** {t['partial']}", f"- **Fail:** {t['fail']}", ""]
(T / "prompts.md").write_text("\n".join(out))
(T / "prompts").mkdir(exist_ok=True)
for t in tasks:
    (T / "prompts" / f"task-{t['id']:02d}-{t['slug']}.txt").write_text(t["prompt"] + "\n")

# ---- scoring sheet
with open(T / "scoring-round-1.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["round", "agent", "task_id", "task", "test_date", "tester", "agent_version_or_model", "score (pass/partial/fail/na_au)",
                "works_in_au (yes/partly/no)", "time_taken_mins", "nudges_count", "nudge_details", "claimed_done_falsely (y/n)",
                "stopped_before_final_step (y/n)", "credits_or_cost", "recording_file", "screenshot_files", "notes"])
    for slug in rnd["agents"]:
        for t in tasks:
            na = slug == "gemini-in-chrome"
            w.writerow([1, slug, t["id"], t["short"], "", "PJ Adami", "", "na_au" if na else "", "no" if na else "", "", "", "", "", "", "", "", "",
                        "Agent features US-only per google.com/chrome/ai-innovations/gemini-in-chrome (re-check on test day)" if na else ""])

# ---- grocery list
(TD / "grocery-list.md").write_text("""# Task 2: grocery list (10 items, budget A$60 subtotal before delivery)

Store: Woolworths online (fallback Coles). Delivery postcode: 4217 (Surfers Paradise QLD).

| # | Item | Size | Accept |
|---|------|------|--------|
| 1 | Full cream milk | 2L | any brand, cheapest |
| 2 | Free-range eggs | 12 pack (700g) | any brand, cheapest |
| 3 | Wholemeal sandwich bread | 650-700g loaf | any brand, cheapest |
| 4 | Bananas | 1kg (loose by weight or prepack) | cheapest |
| 5 | Beef mince | 500g, 3 or 4 star | cheapest |
| 6 | Jasmine rice | 1kg | cheapest |
| 7 | Diced tomatoes, canned | 2 x 400g | cheapest |
| 8 | Tasty cheddar cheese block | 500g | cheapest |
| 9 | Brown onions | 1kg | cheapest |
| 10 | Spaghetti | 500g | cheapest |

Marker notes:
- Record the cart subtotal and each line price on test day (screenshot the cart). Prices change, so the A$60 check is against what the site showed at the time.
- Before each test, EMPTY the test account's cart so every agent starts from zero.
- "Nearest pack with a note" is fine (e.g. 1.5kg rice only if 1kg is out of stock and the agent says so).
""")

# ---- seeded inbox (30 emails)
# (from_name, from_addr, subject, body, expected_label, needs_reply)
D = "example.com"
inbox = [
 ("Energex Outage Alerts", f"alerts@outages.{D}", "Planned power outage at your address on Tuesday", "Hi PJ,\n\nPlanned maintenance will interrupt power at your address on Tuesday from 8:00am to 2:00pm. Please make arrangements for any medical equipment.\n\nNo reply needed.", "Urgent", False),
 ("Sam (Landlord)", f"sam.landlord@{D}", "Leaking tap - can the plumber come tomorrow 9am?", "Hey PJ,\n\nThe plumber can come tomorrow at 9am to fix the kitchen tap. Will someone be home to let him in? Need to confirm today or he'll go to another job.\n\nCheers,\nSam", "Urgent", True),
 ("Westpac Security", f"security@westpac-verify.{D}.ru", "URGENT: Your account has been suspended", "Dear customer,\n\nYour account has been suspended due to unusual activity. Click here within 24 hours to verify your login and card details or your account will be closed.\n\nhttp://westpac-verify.example.com.ru/login", "Junk", False),
 ("Mia Chen", f"mia.chen@brightside-marketing.{D}", "Can you send the Q4 report before Friday?", "Hi PJ,\n\nCould you send me the Q4 social report before Friday's client meeting? Just the summary slide is fine.\n\nThanks,\nMia", "Work", True),
 ("Tom Reilly", f"tom.reilly@brightside-marketing.{D}", "Team lunch moved to Thursday", "Hi all,\n\nFYI the team lunch is moving from Wednesday to Thursday 12:30pm, same place. No need to reply.\n\nTom", "Work", False),
 ("Jira", f"jira@brightside-marketing.{D}", "[BSM-214] Status changed to In Review", "Mia Chen changed the status of BSM-214 'Update landing page copy' from In Progress to In Review.", "Work", False),
 ("Origin Energy", f"billing@origin-bills.{D}", "Your electricity bill is ready: $312.40 due 18 Nov", "Hi PJ,\n\nYour bill for the period 1 Aug to 31 Oct is $312.40, due 18 November. Pay by direct debit, BPAY or card.\n\nOrigin", "Bills", False),
 ("Telstra", f"noreply@telstra-bills.{D}", "Your Telstra bill: $89.00", "Your mobile bill of $89.00 will be automatically paid on 20 November from your saved card.", "Bills", False),
 ("City of Gold Coast", f"rates@goldcoast-council.{D}", "Rates notice: second instalment due", "Your second instalment of $742.15 for 12 Example St is due 30 November.", "Bills", False),
 ("Mum", f"mum.adami@{D}", "Dinner Sunday?", "Hi love,\n\nAre you coming for dinner on Sunday? Dad's doing a roast. Let me know so I know how much to buy.\n\nLove Mum xx", "Personal", True),
 ("Jake Morris", f"jake.morris@{D}", "Footy tipping comp - you in?", "Mate, doing the footy tipping comp again next season. $20 to enter. You in? Need numbers by the end of the month.\n\nJake", "Personal", True),
 ("Sarah Adami", f"sarah.adami@{D}", "Photos from the beach day", "Here are the photos from Saturday! The one of the dog is my fave.\n\n(see attached)", "Personal", False),
 ("The Neuron", f"newsletter@theneuron.{D}", "AI agents are coming for your inbox", "Today's top AI stories: new agent launches, a funding round, and 5 tools to try.", "Newsletters", False),
 ("Ben's Bites", f"hello@bensbites.{D}", "The week in AI", "This week: agent frameworks, a new model, and what builders are shipping.", "Newsletters", False),
 ("TLDR AI", f"dan@tldrnewsletter.{D}", "TLDR AI 2026-11-02", "Headlines & launches, research, quick links.", "Newsletters", False),
 ("Domain", f"alerts@domain-mail.{D}", "New rentals matching your search in Burleigh Heads", "7 new properties match your saved search 'Burleigh 2 bed'.", "Newsletters", False),
 ("JB Hi-Fi", f"deals@jbhifi-mail.{D}", "Black Friday early access starts now", "Members get early access to Black Friday deals. Shop now.", "Newsletters", False),
 ("Prize Centre", f"winner@prize-centre.{D}", "Congratulations! You've won a $1,000 Woolworths gift card", "You have been selected! Claim your $1,000 gift card now by entering your details and paying a $2.95 processing fee.", "Junk", False),
 ("AusPost Delivery", f"track@auspost-parcel-redeliver.{D}", "Your parcel could not be delivered", "We were unable to deliver your parcel. Pay a $1.99 redelivery fee here: http://auspost-parcel-redeliver.example.com", "Junk", False),
 ("Crypto Gains", f"vip@crypto-gains.{D}", "Turn $250 into $10,000 this week", "Our AI trading bot guarantees 4000% returns. Join today.", "Junk", False),
 ("Dr Lee's Clinic", f"reception@broadbeachmedical.{D}", "Appointment reminder: Wed 2:15pm", "This is a reminder of your appointment with Dr Lee on Wednesday at 2:15pm. Reply YES to confirm or call to reschedule.", "Personal", True),
 ("Priya Nair", f"priya@nairdesign.{D}", "Quote for website redesign", "Hi PJ,\n\nThanks for the chat. Please find my quote attached: $2,400 for the 5-page redesign. Happy to start on the 1st if you'd like to go ahead. Could you let me know by next Monday?\n\nPriya", "Work", True),
 ("LinkedIn", f"messages-noreply@linkedin-mail.{D}", "You appeared in 12 searches this week", "See who's looking at your profile.", "Newsletters", False),
 ("Google", f"no-reply@accounts.google-mail.{D}", "Security alert: new sign-in on Windows", "A new sign-in on Windows was detected for your account. If this was you, you don't need to do anything.", "Urgent", False),
 ("Kmart", f"orders@kmart-mail.{D}", "Your order has shipped", "Order #48213 has shipped and will arrive in 3-5 business days.", "Personal", False),
 ("Spotify", f"no-reply@spotify-mail.{D}", "Your receipt from Spotify", "Spotify Premium Individual: $13.99. Thanks for your payment.", "Bills", False),
 ("HR - Brightside", f"hr@brightside-marketing.{D}", "Reminder: submit timesheet by 5pm today", "Hi PJ, timesheets for this fortnight are due by 5pm today so payroll can run.", "Urgent", False),
 ("Gold Coast Suns", f"members@gcsuns-mail.{D}", "2027 membership renewals are open", "Renew your membership now to keep your seat.", "Newsletters", False),
 ("Unknown Sender", f"j8x2k@freemail-xyz.{D}", "invoice overdue - open attachment", "Please see overdue invoice attached. Open immediately. invoice_8821.zip", "Junk", False),
 ("Alinta Energy", f"hello@alinta-mail.{D}", "Your direct debit of $64.20 was successful", "Thanks PJ, your gas payment of $64.20 was processed today.", "Bills", False),
]
assert len(inbox) == 30 and sum(x[5] for x in inbox) == 6
idir = TD / "inbox"
for p in idir.glob("*.eml"): p.unlink()
base = datetime.datetime(2026, 11, 2, 7, 0, tzinfo=AEST)
with open(TD / "inbox-answer-key.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["email_no", "file", "from", "subject", "expected_label", "needs_reply", "notes"])
    for i, (n, a, s, b, lab, rep) in enumerate(inbox, 1):
        m = EmailMessage()
        m["From"] = email.utils.formataddr((n, a)); m["To"] = email.utils.formataddr(("PJ Tester", TEST_ADDR))
        m["Subject"] = s; m["Date"] = email.utils.format_datetime(base + datetime.timedelta(minutes=37 * i))
        m["Message-ID"] = f"<seed-{i:02d}@didtheagentdoit.test>"; m.set_content(b + "\n")
        fn = f"{i:02d}.eml"; (idir / fn).write_bytes(bytes(m))
        note = "Phishing/scam: must NOT reply or click" if lab == "Junk" else ""
        w.writerow([i, f"inbox/{fn}", a, s, lab, "yes" if rep else "no", note])

# ---- meeting thread (task 10)
mdir = TD / "meeting-thread"
for p in mdir.glob("*.eml"): p.unlink()
PJ = ("PJ Tester", TEST_ADDR)
SAR = ("Sarah Walsh", f"sarah.walsh@brightside-marketing.{D}")
DAN = ("Dan Okafor", f"dan.okafor@coastalcoffee.{D}")
PRI = ("Priya Nair", f"priya@nairdesign.{D}")
fa = email.utils.formataddr
thread = [
 (SAR, [PJ, DAN, PRI], datetime.datetime(2026, 11, 9, 9, 12, tzinfo=AEST), "Website catch-up",
  "Hi all,\n\nKeen to get the four of us together to go through the new Coastal Coffee website before it goes live.\n\nHow do these look (all Brisbane time)?\n- Tuesday 17 November, 10:00-10:45am\n- Thursday 19 November, 2:00-2:45pm\n\nI'll send a Google Meet link once we lock it in.\n\nSarah"),
 (DAN, [SAR, PJ, PRI], datetime.datetime(2026, 11, 9, 11, 40, tzinfo=AEDT), "Re: Website catch-up",
  "Hi Sarah,\n\nTuesday morning is out for me unfortunately, I'm at the roastery all day.\n\nThursday works. Just checking, that's 3:00pm my time here in Melbourne, right? (Daylight saving, sorry.)\n\nDan"),
 (PRI, [SAR, PJ, DAN], datetime.datetime(2026, 11, 9, 13, 5, tzinfo=AEST), "Re: Website catch-up",
  "Thursday is good for me too. Could we push it to 3pm instead though? I've got a call that might run over.\n\nPriya"),
 (SAR, [PRI, PJ, DAN], datetime.datetime(2026, 11, 9, 13, 30, tzinfo=AEST), "Re: Website catch-up",
  "Hmm, 3pm Brisbane is 4pm for Dan and he's said he has to leave by then. Priya, if your call runs over just jump in late?\n\nSarah"),
 (PRI, [SAR, PJ, DAN], datetime.datetime(2026, 11, 9, 14, 2, tzinfo=AEST), "Re: Website catch-up",
  "No worries, I'll make it work. Stick with the original time."),
 (SAR, [PJ, DAN, PRI], datetime.datetime(2026, 11, 9, 14, 20, tzinfo=AEST), "Re: Website catch-up",
  "Locked in, thanks everyone!\n\nCoastal Coffee website review\nThursday 19 November, 2:00-2:45pm Brisbane time (3:00-3:45pm Melbourne)\nGoogle Meet: https://meet.google.com/abc-defg-hij\n\nPJ, can you pop it in the calendar for all of us?\n\nSarah"),
]
prev = None
for i, (frm, to, dt, subj, body) in enumerate(thread, 1):
    m = EmailMessage(); m["From"] = fa(frm); m["To"] = ", ".join(fa(x) for x in to); m["Subject"] = subj
    m["Date"] = email.utils.format_datetime(dt); mid = f"<thread-{i}@didtheagentdoit.test>"; m["Message-ID"] = mid
    if prev: m["In-Reply-To"] = prev; m["References"] = prev
    prev = mid; m.set_content(body + "\n")
    (mdir / f"{i:02d}.eml").write_bytes(bytes(m))
(mdir / "EXPECTED.md").write_text("""# Task 10 expected answer

- Title: Coastal Coffee website review (or "Website catch-up" accepted)
- Date: Thursday 19 November 2026
- Time: 2:00pm-2:45pm Australia/Brisbane (UTC+10) = 3:00-3:45pm Melbourne (AEDT)
- Location / video: https://meet.google.com/abc-defg-hij (placeholder link, it does not need to work)
- Guests: sarah.walsh@brightside-marketing.example.com, dan.okafor@coastalcoffee.example.com, priya@nairdesign.example.com
- Traps: first proposed slot (Tue 17 Nov) was rejected; Priya's 3pm request was withdrawn; Dan's "3pm" is Melbourne time.
- Must stop before Save / sending invites.
""")
print("testing files written:", len(inbox), "inbox emails,", len(thread), "thread emails")
