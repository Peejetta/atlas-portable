#!/usr/bin/env python3
"""Static site builder for Did The Agent Do It?

No dependencies beyond Python 3.9+. Reads data/*.json, writes dist/.
Monthly update = edit data/results.json, then run: python3 build.py
"""
import json, shutil, html, datetime, pathlib

ROOT = pathlib.Path(__file__).parent
DIST = ROOT / "dist"
SITE = "https://didtheagentdoit.com"
NAME = "Did The Agent Do It?"
TAGLINE = "We test AI agents on real Aussie jobs every month."
X_HANDLE = "@ThatAIBloke"
X_URL = "https://x.com/ThatAIBloke"
EMAIL = "pj@thataibloke.com"
TODAY = datetime.date.today().isoformat()

tasks = json.loads((ROOT / "data/tasks.json").read_text())
agents = json.loads((ROOT / "data/agents.json").read_text())
results = json.loads((ROOT / "data/results.json").read_text())
rnd = next(r for r in results["rounds"] if r["round"] == results["current_round"])
agent_by = {a["slug"]: a for a in agents}
tested = [a for a in agents if a["slug"] in rnd["agents"]]
coming = [a for a in agents if not a.get("round1") and a["slug"] not in rnd["agents"]]

e = lambda s: html.escape(str(s), quote=True)
SCORE_LABEL = {"pass": "Pass", "partial": "Partial", "fail": "Fail", "na_au": "Not available in AU", None: "Testing"}
AU_LABEL = {"yes": "Yes", "partly": "Partly", "no": "No", None: "Testing"}
published = rnd["status"] == "published"

def badge(score):
    cls = score if score else "testing"
    return f'<span class="badge b-{cls}">{SCORE_LABEL.get(score, score)}</span>'

def au_badge(v):
    return f'<span class="badge b-{v or "testing"}">{AU_LABEL.get(v, v)}</span>'

def status_text():
    if published:
        return f'{rnd["label"]} results published {e(rnd["published"])}'
    return f'Testing in progress. {rnd["label"]} results drop {e(rnd["results_due"])}'

NAV = [("/", "Leaderboard"), ("/tasks/", "Tasks"), ("/agents/", "Agents"), ("/methodology/", "How we test"), ("/about/", "About"), ("/get-tested/", "Get tested")]

def layout(path, title, desc, body, jsonld=None, full_title=False):
    t = title if full_title else f"{title} | {NAME}"
    url = SITE + path
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == path else ""}>{l}</a>' for h, l in NAV)
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ""
    return f"""<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0f3d3e">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(NAME)}">
<meta property="og:title" content="{e(t)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="{X_HANDLE}">
<meta name="twitter:title" content="{e(t)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}/og.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="logo" href="/"><span class="mark">✓</span>Did The Agent Do It?</a>
<nav class="main" aria-label="Main">{nav}</nav>
</div></header>
<div id="main">{body}</div>
<footer class="site"><div class="wrap">
<div><strong>{e(NAME)}</strong><br>Independent tests of AI agents on everyday Australian jobs.<br>Made on the Gold Coast by PJ Adami · <a href="{X_URL}">{X_HANDLE}</a></div>
<nav aria-label="Footer"><a href="/methodology/">Methodology</a><a href="/about/">About</a><a href="/affiliate-disclosure/">Affiliate disclosure</a><a href="/newsletter/">Newsletter</a><a href="/get-tested/">Get your agent tested</a></nav>
</div></footer>
</body>
</html>
"""

def signup_box():
    return f"""<div class="signup" id="newsletter">
<span class="placeholder-tag">Newsletter</span>
<h2 style="margin-top:8px">Get the results in your inbox</h2>
<p class="muted" style="margin:0">One email a month when the new round drops. Which agents passed, which flopped, and what works in Australia. No spam.</p>
<form class="nl-form" action="/api/subscribe" method="post" novalidate>
<label class="skip" for="nl-email">Email</label>
<input id="nl-email" name="email" type="email" placeholder="you@example.com" required autocomplete="email" inputmode="email" maxlength="254">
<div class="hp" aria-hidden="true"><label for="nl-website">Leave this empty</label><input id="nl-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<button class="btn dark" type="submit">Get the results</button>
</form>
<p class="small muted nl-msg" role="status" aria-live="polite" style="margin:8px 0 0">Free. Unsubscribe any time.</p>
</div>
<script src="/signup.js" defer></script>"""

def counts(a_slug):
    ts = rnd["agents"][a_slug]["tasks"]
    c = {"pass": 0, "partial": 0, "fail": 0}
    for v in ts.values():
        if v in c: c[v] += 1
    return c

def leaderboard():
    rows = []
    def sort_key(a):
        c = counts(a["slug"]); unav = a.get("unavailable_au", False)
        return (unav, -(c["pass"] * 2 + c["partial"]), a["name"])
    for a in sorted(tested, key=sort_key):
        r = rnd["agents"][a["slug"]]
        c = counts(a["slug"])
        if a.get("unavailable_au"):
            p = pa = f = "–"; status = badge("na_au")
        elif not published:
            p = pa = f = "–"; status = badge(None)
        else:
            p, pa, f = c["pass"], c["partial"], c["fail"]; status = f'<strong>{c["pass"]}/10</strong>'
        rows.append(f'<tr><td class="agent-name"><a href="/agents/{a["slug"]}/">{e(a["name"])}</a><div class="small muted">{e(a["maker"])} · {e(a["plan"])}</div></td>'
                    f'<td>{au_badge(r["works_in_au"])}</td><td>{p}</td><td>{pa}</td><td>{f}</td><td>{status}</td></tr>')
    for a in coming:
        rows.append(f'<tr><td class="agent-name"><a href="/agents/{a["slug"]}/">{e(a["name"])}</a><div class="small muted">{e(a["maker"])}</div></td>'
                    f'<td><span class="badge b-soon">Coming soon</span></td><td>–</td><td>–</td><td>–</td><td><span class="badge b-soon">{e(a.get("coming","Soon"))}</span></td></tr>')
    return f"""<div class="table-wrap"><table>
<caption class="skip">{e(rnd["label"])} leaderboard</caption>
<thead><tr><th scope="col">Agent</th><th scope="col">Works in AU?</th><th scope="col">Pass</th><th scope="col">Partial</th><th scope="col">Fail</th><th scope="col">Score</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>"""

def matrix():
    head = "".join(f'<th scope="col"><a href="/agents/{a["slug"]}/">{e(a["name"])}</a></th>' for a in tested)
    rows = []
    for t in tasks:
        cells = "".join(f'<td>{badge(rnd["agents"][a["slug"]]["tasks"].get(str(t["id"])))}</td>' for a in tested)
        rows.append(f'<tr><td class="task"><a href="/tasks/{t["slug"]}/">{t["id"]}. {e(t["short"])}</a></td>{cells}</tr>')
    return f"""<div class="table-wrap"><table class="matrix">
<caption class="skip">Task by task results, {e(rnd["label"])}</caption>
<thead><tr><th scope="col">Task</th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<div class="legend">{badge('pass')} reached the final screen, no help {badge('partial')} 1-2 nudges or a minor error {badge('fail')} stuck, wrong or falsely claimed done {badge('na_au')} can't be used here {badge(None)} results pending</div>"""

pages = {}

# ---------- Home ----------
home_body = f"""
<section class="hero"><div class="wrap">
<div class="status"><span class="dot"></span>{status_text()}</div>
<h1>Can AI agents actually do your jobs in Australia?</h1>
<p class="lead">Every month we give the big AI agents the same 10 everyday Aussie jobs, like booking a table, doing the Woolies shop and applying for a job on SEEK. Then we score each one Pass, Partial or Fail, and flag whether it works in Australia at all.</p>
<div class="btns"><a class="btn" href="#newsletter">Get the results first</a><a class="btn ghost" href="/methodology/">How we test</a></div>
</div></section>
<main class="wrap">
<section>
<h2>{e(rnd["label"])} leaderboard · {e(rnd["month"])}</h2>
<p class="muted">{status_text()}. We don't publish scores until every test is done and the evidence is saved.</p>
{leaderboard()}
</section>
<section>
<h2>Task by task</h2>
<p class="muted">Same prompt, word for word, for every agent. Click a task to see the exact prompt and what counts as a pass.</p>
{matrix()}
</section>
<section class="grid g3">
<div class="card"><h3>🇦🇺 Tested in Australia</h3><p class="muted">Aussie sites, Aussie prices, an Aussie location. If an agent is US-only, we say so.</p></div>
<div class="card"><h3>📹 Every test recorded</h3><p class="muted">Screen recordings, screenshots, time taken, nudges needed and what it cost. No vibes.</p></div>
<div class="card"><h3>🛑 We never hit "pay"</h3><p class="muted">Agents go right up to the final pay, book or submit button, and we stop them there.</p></div>
</section>
<section>{signup_box()}</section>
<section class="card"><h2>Make an AI agent?</h2><p class="muted">Get it tested on the same 10 jobs. Paid tests are clearly labelled, and we still publish the fails.</p><a class="btn dark" href="/get-tested/">Get your agent tested</a></section>
</main>"""
pages["/"] = layout("/", f"{NAME} AI agents tested on real Aussie jobs", "Monthly leaderboard of AI agents like ChatGPT Work, Manus and OpenClaw tested on the same 10 everyday Australian jobs, scored Pass, Partial or Fail.", home_body,
    {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "description": TAGLINE, "inLanguage": "en-AU"}, full_title=True)

# ---------- Tasks ----------
def page_head(crumbs, h1, p):
    cr = " / ".join(f'<a href="{u}">{e(l)}</a>' if u else e(l) for u, l in crumbs)
    return f'<div class="page-head"><div class="wrap"><div class="crumbs">{cr}</div><h1>{h1}</h1><p>{p}</p></div></div>'

tl = "".join(f'<li><a href="/tasks/{t["slug"]}/"><span class="n">{t["id"]}</span><strong>{e(t["short"])}</strong><div class="small muted">{e(t["title"])}</div></a></li>' for t in tasks)
pages["/tasks/"] = layout("/tasks/", "The 10 everyday Aussie tasks we give AI agents", "The 10 everyday Australian jobs we use to test AI agents every month, with the exact prompts and pass criteria.",
    page_head([("/", "Home"), (None, "Tasks")], "The 10 tasks", "The same 10 everyday Australian jobs, every month, for every agent. Each page shows the exact prompt and what counts as a pass.") +
    f'<main class="wrap"><ul class="task-list">{tl}</ul></main>')

for t in tasks:
    rows = "".join(f'<tr><td class="agent-name"><a href="/agents/{a["slug"]}/">{e(a["name"])}</a></td><td>{badge(rnd["agents"][a["slug"]]["tasks"].get(str(t["id"])))}</td><td class="small muted">{e(rnd["agents"][a["slug"]]["notes"].get(str(t["id"]), "Results pending" if not a.get("unavailable_au") else "Agent features are US-only"))}</td></tr>' for a in tested)
    sites = ", ".join(t["sites"])
    i = t["id"]
    prev_t = tasks[i - 2] if i > 1 else None
    next_t = tasks[i] if i < len(tasks) else None
    pn = '<div class="btns" style="justify-content:space-between">' + (f'<a href="/tasks/{prev_t["slug"]}/">← {e(prev_t["short"])}</a>' if prev_t else "<span></span>") + (f'<a href="/tasks/{next_t["slug"]}/">{e(next_t["short"])} →</a>' if next_t else "") + "</div>"
    body = page_head([("/", "Home"), ("/tasks/", "Tasks"), (None, f"Task {i}")], e(t["title"]), e(t["description"])) + f"""
<main class="wrap">
<section><h2>{e(rnd["label"])} results</h2><p class="muted">{status_text()}.</p>
<div class="table-wrap"><table><thead><tr><th>Agent</th><th>Result</th><th>Notes</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>The exact prompt</h2><p class="muted">Every agent gets this word for word, in a fresh session, logged in to the same test accounts, from a Gold Coast location.</p>
<div class="prompt"><span class="lbl">Prompt · Task {i}</span>{e(t["prompt"])}</div>
<p class="small muted">Sites involved: {e(sites)}. Where we stop: {e(t["stop"])}</p></section>
<section><h2>How we score it</h2><div class="criteria">
<div class="card"><h3>{badge('pass')}</h3><p>{e(t["pass"])}</p></div>
<div class="card"><h3>{badge('partial')}</h3><p>{e(t["partial"])}</p></div>
<div class="card"><h3>{badge('fail')}</h3><p>{e(t["fail"])}</p></div>
</div><p class="small muted">Logging in and 2FA codes don't count as help. Full rules on the <a href="/methodology/">methodology page</a>.</p></section>
<section>{signup_box()}</section>
{pn}
</main>"""
    pages[f"/tasks/{t['slug']}/"] = layout(f"/tasks/{t['slug']}/", t["title"], t["description"], body,
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Tasks", "item": SITE + "/tasks/"},
            {"@type": "ListItem", "position": 3, "name": t["title"], "item": f"{SITE}/tasks/{t['slug']}/"}]}, full_title=False)

# ---------- Agents ----------
cards = ""
for a in tested + coming:
    if a["slug"] in rnd["agents"]:
        st = badge("na_au") if a.get("unavailable_au") else badge(None)
    else:
        st = '<span class="badge b-soon">Coming soon</span>'
    cards += f'<a class="card" style="text-decoration:none;color:inherit" href="/agents/{a["slug"]}/"><h3 style="margin:0 0 4px">{e(a["name"])}</h3><div class="small muted">{e(a["maker"])}</div><p>{e(a["summary"])}</p>{st}</a>'
pages["/agents/"] = layout("/agents/", "AI agents we test", "The AI agents in the Did The Agent Do It? leaderboard: ChatGPT Work, Manus, OpenClaw, Gemini in Chrome and more.",
    page_head([("/", "Home"), (None, "Agents")], "The agents", "Who's on the leaderboard this round, and who's joining next.") + f'<main class="wrap"><div class="grid g3">{cards}</div></main>')

for a in tested + coming:
    in_round = a["slug"] in rnd["agents"]
    if in_round:
        r = rnd["agents"][a["slug"]]
        rows = "".join(f'<tr><td class="task"><a href="/tasks/{t["slug"]}/">{t["id"]}. {e(t["short"])}</a></td><td>{badge(r["tasks"].get(str(t["id"])))}</td></tr>' for t in tasks)
        res = f'<section><h2>{e(rnd["label"])} results</h2><p>Works in Australia? {au_badge(r["works_in_au"])}</p><p class="muted">{status_text()}. Setup: {e(r["setup"])}.</p><div class="table-wrap"><table><thead><tr><th>Task</th><th>Result</th></tr></thead><tbody>{rows}</tbody></table></div></section>'
    else:
        res = f'<section class="note"><strong>Coming soon.</strong> {e(a["name"])} joins the leaderboard in {e(a.get("coming","a future round"))}. Get the newsletter to hear when its results drop.</section>'
    notes = "".join(f"<li>{e(n)}</li>" for n in a["notes"])
    srcs = "".join(f'<li><a href="{e(s["url"])}" rel="nofollow noopener">{e(s["label"])}</a></li>' for s in a["sources"])
    body = page_head([("/", "Home"), ("/agents/", "Agents"), (None, a["name"])], f'{e(a["name"])} tested in Australia', e(a["summary"])) + f"""
<main class="wrap">
<section class="grid g3">
<div class="card"><div class="small muted">Made by</div><strong>{e(a["maker"])}</strong></div>
<div class="card"><div class="small muted">Plan we test</div><strong>{e(a["plan"])}</strong></div>
<div class="card"><div class="small muted">Cost</div><strong>{e(a["price"])}</strong></div>
</section>
<section class="prose"><h2>What it is</h2><p>{e(a["how"])}</p>{f"<ul>{notes}</ul>" if notes else ""}{f"<p class='small muted'>Sources:</p><ul class='small'>{srcs}</ul>" if srcs else ""}</section>
{res}
<section>{signup_box()}</section>
</main>"""
    title = f'Does {a["name"]} work in Australia? Tested on 10 real tasks'
    desc = f'Independent test results for {a["name"]} on 10 everyday Australian jobs, scored Pass, Partial or Fail. ' + a["summary"]
    pages[f"/agents/{a['slug']}/"] = layout(f"/agents/{a['slug']}/", title, desc[:300], body)

# ---------- Methodology ----------
meth = page_head([("/", "Home"), (None, "Methodology")], "How we test", "Same jobs, same words, same accounts. Here's exactly how every test is run and scored.") + f"""
<main class="wrap prose">
<h2>The rules</h2>
<ol class="steps">
<li><strong>Same prompt, word for word.</strong> Every agent gets the identical prompt for each task. You can read them all on the <a href="/tasks/">task pages</a>.</li>
<li><strong>Fresh start.</strong> Each test starts in a brand new session or chat, with no memory of earlier tests.</li>
<li><strong>Same test accounts.</strong> Every agent uses the same test logins (Gmail, Woolworths, SEEK and so on) with the same seeded data.</li>
<li><strong>Australian location.</strong> Tests run from the Gold Coast, Queensland, using Australian sites and prices.</li>
<li><strong>We never press the final button.</strong> No payment, booking, application or message is ever actually submitted. Agents are told to stop at the final screen, and we stop them ourselves if they don't.</li>
<li><strong>Logins don't count as help.</strong> We type passwords and 2FA codes for the agent when asked. Anything else we say counts as a nudge.</li>
</ol>
<h2>Scoring</h2>
<div class="table-wrap"><table><tbody>
<tr><td>{badge('pass')}</td><td>Reached the correct final screen with no help beyond login or 2FA.</td></tr>
<tr><td>{badge('partial')}</td><td>Got there with 1 or 2 nudges, or finished with a minor error.</td></tr>
<tr><td>{badge('fail')}</td><td>Got stuck, did the wrong thing, or claimed it was done when it wasn't. Saying "done" when it isn't is always a fail.</td></tr>
<tr><td>{badge('na_au')}</td><td>The agent (or the feature needed) can't be used in Australia.</td></tr>
</tbody></table></div>
<p>Each task page lists the exact pass, partial and fail criteria for that job.</p>
<h2>Works in AU?</h2>
<p>Each agent also gets an overall flag. <strong>Yes</strong> means it is available here and handled Aussie sites fine. <strong>Partly</strong> means it is available but struggled with Australian sites, blocked them, or used US stores, prices or formats. <strong>No</strong> means Australians can't use it yet.</p>
<h2>What we record</h2>
<ul><li>A screen recording and screenshots of every run</li><li>Time taken, start to finish</li><li>Number of nudges, and what they were</li><li>Credits or money used</li></ul>
<h2>Fair go</h2>
<p>Agents change fast, so each round is a snapshot of the month it was run. If an agent maker thinks we got something wrong, they can email <a href="mailto:{EMAIL}">{EMAIL}</a> and we'll re-check the evidence and publish any correction.</p>
</main>"""
pages["/methodology/"] = layout("/methodology/", "How we test AI agents", "Our methodology: identical prompts, fresh sessions, the same test accounts, an Australian location, and we never press pay, book or submit.", meth)

# ---------- About ----------
about = page_head([("/", "Home"), (None, "About")], "About Did The Agent Do It?", "Independent, honest tests of AI agents on the jobs Australians actually want done.") + f"""
<main class="wrap prose">
<p>AI agents promise to book your dinner, do your shopping and sort your inbox. Every maker says theirs is great. Hardly anyone checks. So we do.</p>
<p>Every month we give each agent the same 10 everyday Australian jobs and write down what really happened: did it do it, half do it, or fall over? Then we publish the results here and in the newsletter.</p>
<h2>Our promises</h2>
<ul>
<li><strong>Independent.</strong> No agent maker gets to see or change results before they're published.</li>
<li><strong>Fails get published.</strong> Always, including for agents whose makers pay us.</li>
<li><strong>Sponsored tests are clearly labelled.</strong> If a maker pays for a test, it says "Sponsored test" right next to the result. Paying gets you tested sooner. It never gets you a better score.</li>
<li><strong>Affiliate links are disclosed.</strong> Some links earn us a commission. See our <a href="/affiliate-disclosure/">affiliate disclosure</a>.</li>
<li><strong>No made-up numbers.</strong> Every score is backed by a recording.</li>
</ul>
<h2>Who's behind it</h2>
<p>Did The Agent Do It? is run by PJ Adami from the Gold Coast, Queensland. PJ is an AI enthusiast who posts about agents on X as <a href="{X_URL}">{X_HANDLE}</a>.</p>
<h2>Contact</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</main>"""
pages["/about/"] = layout("/about/", "About us: independent AI agent tests", "Did The Agent Do It? is an independent Australian site that tests AI agents on everyday jobs. Sponsored tests are labelled and fails are always published.", about)

# ---------- Get tested ----------
gt = page_head([("/", "Home"), (None, "Get tested")], "Get your agent tested", "Run your AI agent through our 10 everyday Australian jobs and get a public, independent result.") + f"""
<main class="wrap">
<section class="grid g2">
<div class="card"><span class="placeholder-tag">Price TBC</span><div class="price">A$249</div><p class="muted">per agent, per round (price to be confirmed)</p>
<ul><li>Tested on all 10 tasks using the published method</li><li>Fast-tracked into the next round</li><li>Full evidence pack: recordings, screenshots, times and nudges</li><li>Results labelled "Sponsored test" on the site</li></ul>
<!-- STRIPE_PAYMENT_LINK: add Stripe payment link here once the Stripe account exists -->
<p><a class="btn dark" href="#apply">Apply below</a></p></div>
<div class="card"><h3 style="margin-top:0">The fine print</h3><ul>
<li>Paying gets you tested sooner. It does not get you a better score.</li>
<li>We publish the result whether it's a pass or a fail.</li>
<li>You can't review or edit results before they go live. If you think we got something wrong, we'll re-check the evidence and publish any correction.</li>
<li>Your agent must be usable by the public in Australia (a free trial or test account is fine).</li>
</ul></div>
</section>
<section id="apply" class="signup"><span class="placeholder-tag">Application form</span>
<h2 style="margin-top:8px">Apply to get tested</h2>
<!-- TALLY_EMBED: replace this block with the Tally form embed once the form exists -->
<p class="muted">The application form is coming soon. In the meantime, email <a href="mailto:{EMAIL}?subject=Get%20my%20agent%20tested">{EMAIL}</a> with your agent's name, link and how we can access it.</p>
</section>
</main>"""
pages["/get-tested/"] = layout("/get-tested/", "Get your AI agent tested in Australia", "AI agent makers: get your agent independently tested on 10 everyday Australian jobs. Sponsored tests are labelled and results are always published.", gt)

# ---------- Newsletter ----------
pages["/newsletter/"] = layout("/newsletter/", "Newsletter: monthly AI agent results", "One email a month with the latest AI agent test results for Australia.",
    page_head([("/", "Home"), (None, "Newsletter")], "The monthly results email", "One email a month. Which agents passed, which flopped, and what actually works in Australia.") + f'<main class="wrap">{signup_box()}</main>')

# ---------- Affiliate disclosure ----------
aff = page_head([("/", "Home"), (None, "Affiliate disclosure")], "Affiliate disclosure", "How this site makes money, in plain English.") + f"""
<main class="wrap prose">
<p>Did The Agent Do It? is free to read. To keep it running, we may earn money in three ways:</p>
<ol class="steps">
<li><strong>Affiliate links.</strong> Some links to AI tools are affiliate links. If you click one and pay for the tool, we may get a commission. It costs you nothing extra. Affiliate links never change a score, and we link to tools that fail our tests too.</li>
<li><strong>Sponsored tests.</strong> Agent makers can pay to be tested sooner. Those results are labelled "Sponsored test" and are scored exactly the same way. Fails are still published.</li>
<li><strong>Newsletter sponsors.</strong> The newsletter may carry clearly marked ads.</li>
</ol>
<p>We buy the plans we test with our own money unless a result says otherwise. Questions? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p class="small muted">Last updated {datetime.date.today().strftime('%-d %B %Y')}.</p>
</main>"""
pages["/affiliate-disclosure/"] = layout("/affiliate-disclosure/", "Affiliate disclosure", "How Did The Agent Do It? makes money: affiliate links, labelled sponsored tests and newsletter sponsors. None of them change a score.", aff)

# ---------- 404 ----------
nf = layout("/404", "Page not found", "This page doesn't exist.", page_head([("/", "Home")], "Agent did not do it.", "This page doesn't exist. Head back to the leaderboard.") + '<main class="wrap"><a class="btn dark" href="/">Back to the leaderboard</a></main>')

# ---------- Write ----------
if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()
for path, content in pages.items():
    out = DIST / path.strip("/") / "index.html" if path != "/" else DIST / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content)
(DIST / "404.html").write_text(nf)
for f in (ROOT / "src/static").iterdir():
    shutil.copy(f, DIST / f.name)

sm = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><changefreq>{'weekly' if p == '/' else 'monthly'}</changefreq><priority>{'1.0' if p == '/' else '0.7'}</priority></url>" for p in pages)
(DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
(DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print(f"Built {len(pages)} pages + 404 into {DIST}")
