#!/usr/bin/env python3
"""Builds the static HTML pages from shared header/footer + data/rebates.json."""
import json, pathlib, html
root = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((root/"data/rebates.json").read_text())
F = D["federal"]
NAV = [("index.html","Home"),("calculator.html","Rebate calculator"),("state-schemes.html","State schemes"),
       ("what-aussies-paid.html","What Aussies paid"),("get-quotes.html","Get quotes"),("about.html","About")]
SRC = {s["url"]: s for s in F["sources"]}
def srclist(urls):
    items = "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{html.escape(SRC[u]["title"]) if u in SRC else u}</a></li>' for u in urls)
    return f'<ul class="src">{items}</ul><p class="src">Checked <span data-checked></span>. Always confirm with the official source before you buy.</p>'
NEWS = '''<section class="card news" id="newsletter"><h2 style="margin-top:0">Get the rebate alert</h2>
<p>One short email when the rebate changes, plus real prices people paid. Free. Unsubscribe any time.</p>
<form action="#newsletter-placeholder" method="post" data-placeholder><label class="sr" for="nl-email">Email</label>
<input id="nl-email" name="email" type="email" required placeholder="you@example.com" autocomplete="email"><button class="btn" type="submit">Sign me up</button></form>
<p class="msg src" role="status"></p></section>'''
def page(fn, title, desc, body):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h==fn else ""}>{t}</a>' for h,t in NAV)
    out = f'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/style.css"></head><body>
<header class="site"><div class="wrap"><a class="logo" href="index.html">Battery Rebate <span>Watch</span></a><nav class="main" aria-label="Main">{nav}</nav></div></header>
<main><div class="wrap">{body}</div></main>
<footer class="site"><div class="wrap"><p><b>Battery Rebate Watch is not a government website.</b> General information only, not financial advice. We may earn a fee if you request quotes through partner links. <a href="about.html">About, disclaimer and affiliate disclosure</a>.</p>
<p>Rebate data last checked <span data-checked></span> against official sources.</p></div></footer>
<script src="assets/data.js"></script><script src="assets/app.js" defer></script></body></html>'''
    (root/fn).write_text(out)

sched_rows = '<table><thead><tr><th>Battery installed</th><th>STCs per usable kWh</th></tr></thead><tbody id="schedule"></tbody></table>'
fed_srcs = [s["url"] for s in F["sources"]]

page("index.html","Battery Rebate Watch: the home battery rebate drops on 1 January 2027",
 "Countdown to the next Cheaper Home Batteries rebate cut, a plain-English explainer and a free rebate calculator.",
f'''<section class="card hero"><h1>The battery rebate drops on <span data-next-date>1 January 2027</span></h1>
<p>The federal factor falls from <b data-cur>6.8</b> to <b data-next>5.7</b> STCs per usable kWh. That is about 16% less rebate on the first 14 kWh. What counts is the day your battery is <b>installed</b>, not the day you sign.</p>
<div class="count" id="countdown" aria-live="off"><div><b data-d>–</b><small>days</small></div><div><b data-h>–</b><small>hours</small></div><div><b data-m>–</b><small>mins</small></div><div><b data-s>–</b><small>secs</small></div></div>
<p class="src" style="color:#cfe9df">Counting down to midnight Sydney time (AEDT).</p>
<div class="btns"><a class="btn light" href="calculator.html">Work out my rebate</a><a class="btn" href="#newsletter" style="background:#0b5e48">Get the alert</a></div></section>

<h2>The Cheaper Home Batteries Program in plain English</h2>
<div class="card"><ul>
<li><b>What it is:</b> an Australian Government discount of around 30% off the upfront cost of a home battery, for batteries from 5 kWh to 100 kWh connected to new or existing solar.</li>
<li><b>How you get it:</b> you don't apply to the government. Your installer takes it off your invoice. It is paid through certificates called STCs that the installer (or their agent) creates and sells.</li>
<li><b>How much:</b> it depends on your battery's <b>usable</b> capacity (kWh). Since 1 May 2026 the first 14 kWh gets the full factor, 14 to 28 kWh gets 60%, and 28 to 50 kWh gets 15%. Nothing above 50 kWh earns certificates.</li>
<li><b>It shrinks every 6 months:</b> the factor drops each 1 January and 1 July until 2030. Your rate is set by your installation date.</li>
<li><b>Who runs it:</b> the Clean Energy Regulator runs it, and the government funds it.</li>
</ul>
<p>Example: a battery with 13.5 kWh usable capacity creates 91 STCs if installed in 2026 (factor 6.8), or 76 STCs from 1 January 2027 (factor 5.7). At $40 per STC that is about $3,640 versus $3,040. <a href="calculator.html">Try your size</a>.</p>
<p class="note">$40 is the fixed STC Clearing House price (excluding GST). Open-market prices change daily and the discount your installer passes on may be lower. Always ask for the STC count and the dollar discount on your quote.</p></div>

<h2>The step-down schedule</h2>
<div class="card">{sched_rows}</div>
<div class="card"><p>{html.escape(F["uptake_stat"]["text"])} <a href="{F["uptake_stat"]["source_url"]}" target="_blank" rel="noopener">Minister for Climate Change and Energy, 15 October 2026</a>.</p></div>
{NEWS}
<h2>Sources</h2>{srclist(fed_srcs)}''')

page("calculator.html","Battery rebate calculator (federal STC discount) | Battery Rebate Watch",
 "Estimate your Cheaper Home Batteries discount now and after the 1 January 2027 step-down.",
f'''<h1>Rebate calculator</h1><p class="lead">Estimate the federal Cheaper Home Batteries discount for your battery now and after the next step-down.</p>
<form class="card" id="calc"><label for="kwh">Battery usable capacity (kWh)</label><input id="kwh" name="kwh" type="number" inputmode="decimal" min="0" max="100" step="0.1" value="13.5">
<p class="src">Use <b>usable</b> capacity from the spec sheet (it's usually less than the nominal figure on the label).</p>
<label for="price">STC price assumption ($ per STC, excl. GST)</label><input id="price" name="price" type="number" inputmode="decimal" min="0" max="40" step="0.5" value="{F["stc_price"]["clearing_house_price_aud_ex_gst"]}">
<p class="src">$40 is the fixed STC Clearing House price (excl. GST). Open-market prices vary daily, so your real discount may be lower.</p></form>
<div id="calc-out" aria-live="polite"></div>
<div class="card"><h2 style="margin-top:0">How it's worked out</h2><ol>
<li>First 14 kWh × factor × 100%</li><li>Next 14 kWh (14 to 28) × factor × 60%</li><li>Next 22 kWh (28 to 50) × factor × 15%</li><li>Add them up and round down to whole STCs, then multiply by the STC price.</li></ol>
<p>Current factor: <b data-cur></b>. From <span data-next-date></span>: <b data-next></b>. The factor that applies is set by your <b>installation date</b>.</p>
<p class="note">This is an estimate only, not a quote. It covers the federal discount only. See <a href="state-schemes.html">state schemes</a> for extra help where you live. For an official cross-check, use the Clean Energy Regulator's REC Registry STC calculator.</p></div>
<h2>STC factor schedule</h2><div class="card">{sched_rows}</div>
<h2>Sources</h2>{srclist(fed_srcs)}''')

def pill(s):
    cls = "closed" if any(w in s.lower() for w in ["closed","cap reached"]) else ("unk" if "no state" in s.lower() else "")
    return f'<span class="pill {cls}">{html.escape(s)}</span>'
states = "".join(f'''<div class="card" id="{s["state"].lower()}"><h2 style="margin-top:0">{s["state"]} {pill(s["status"])}</h2><p>{html.escape(s["summary"])}</p>
{('<p class="note">'+html.escape(s["verification_note"])+'</p>') if s.get("verification_note") else ''}
<ul class="src">{"".join(f'<li><a href="{u}" target="_blank" rel="noopener">{u}</a></li>' for u in s["source_urls"])}</ul></div>''' for s in D["states"])
page("state-schemes.html","State battery rebates and loans (NSW, WA, VIC, SA, ACT, NT, QLD, TAS) | Battery Rebate Watch",
 "What each state offers on top of the federal Cheaper Home Batteries discount, from official sources.",
f'''<h1>State schemes</h1><p class="lead">What each state and territory offers <b>on top of</b> the federal discount. From official sources, checked <span data-checked></span>.</p>
<p>Jump to: {" · ".join(f'<a href="#{s["state"].lower()}">{s["state"]}</a>' for s in D["states"])}</p>{states}{NEWS}''')

page("what-aussies-paid.html","What Aussies paid for home batteries | Battery Rebate Watch",
 "Real battery prices shared by Australian households. Share your quote to help others.",
'''<h1>What Aussies paid</h1><p class="lead">Real prices from real households, so you can tell if your quote is fair.</p>
<div class="card empty"><p style="font-size:2rem;margin:0">🔋</p><h2 style="margin-top:.2em">Coming soon</h2><p>We're collecting the first real quotes now. We only publish prices people actually share with us. We never make them up.</p></div>
<h2>Share your quote (takes 1 minute)</h2>
<form class="card" action="#quote-submission-placeholder" method="post" data-placeholder>
<label for="q-state">State</label><select id="q-state" name="state" required><option value="">Choose…</option><option>NSW</option><option>VIC</option><option>QLD</option><option>WA</option><option>SA</option><option>TAS</option><option>ACT</option><option>NT</option></select>
<label for="q-pc">Postcode (optional)</label><input id="q-pc" name="postcode" inputmode="numeric" pattern="[0-9]{4}" maxlength="4">
<label for="q-brand">Battery brand and model</label><input id="q-brand" name="model" required placeholder="e.g. brand + model">
<label for="q-kwh">Usable capacity (kWh)</label><input id="q-kwh" name="usable_kwh" type="number" step="0.1" min="0" required>
<label for="q-price">Price you paid or were quoted, after the federal discount ($ incl. GST)</label><input id="q-price" name="price_after_rebate" type="number" min="0" required>
<label for="q-disc">Federal discount shown on the quote ($, optional)</label><input id="q-disc" name="federal_discount" type="number" min="0">
<label for="q-stage">Is this</label><select id="q-stage" name="stage"><option>A quote I received</option><option>What I actually paid (installed)</option></select>
<label for="q-month">Month of quote or install</label><input id="q-month" name="month" type="month">
<label><input type="checkbox" name="consent" required style="width:auto"> I agree my anonymous price can be published (no names, no addresses).</label>
<button class="btn" type="submit" style="margin-top:12px">Share my price</button><p class="msg src" role="status"></p></form>''' + NEWS)

page("get-quotes.html","Get battery quotes | Battery Rebate Watch",
 "Compare quotes from accredited installers before the rebate step-down.",
'''<h1>Get quotes</h1><p class="lead">Get 2 or 3 quotes before you sign. Installs book out ahead of each rebate cut, so start early.</p>
<div class="card"><h2 style="margin-top:0">What a good quote shows</h2><ul><li>Battery brand, model and <b>usable</b> kWh</li><li>The number of STCs and the dollar discount, on separate lines</li><li>The expected installation date (this sets your rebate factor)</li><li>Any state incentive or VPP offer, listed separately</li><li>Warranty terms</li></ul></div>
<div class="grid2">
<div class="card slot"><span class="pill unk">PLACEHOLDER: Partner slot 1</span><h3>Quote partner A</h3><p>Reserved for an affiliate quote partner (for example Solar Sumo). Not live. No partner has been signed up.</p><a class="btn" href="#" aria-disabled="true" onclick="return false">Coming soon</a></div>
<div class="card slot"><span class="pill unk">PLACEHOLDER: Partner slot 2</span><h3>Quote partner B</h3><p>Reserved for an affiliate quote partner (for example Solar Choice). Not live.</p><a class="btn" href="#" aria-disabled="true" onclick="return false">Coming soon</a></div>
<div class="card slot"><span class="pill unk">PLACEHOLDER: Partner slot 3</span><h3>Quote partner C</h3><p>Reserved for an affiliate partner (for example VoltX via Commission Factory). Not live.</p><a class="btn" href="#" aria-disabled="true" onclick="return false">Coming soon</a></div>
<div class="card slot"><span class="pill unk">PLACEHOLDER: Partner slot 4</span><h3>Quote partner D</h3><p>Reserved for an affiliate partner (for example Why Solar). Not live.</p><a class="btn" href="#" aria-disabled="true" onclick="return false">Coming soon</a></div></div>
<p class="note"><b>Affiliate disclosure:</b> once these links are live, we may be paid a fee if you request quotes through them. That never changes the rebate figures we publish. <a href="about.html#affiliates">More</a>.</p>''' + NEWS)

page("about.html","About and disclaimer | Battery Rebate Watch",
 "Who runs Battery Rebate Watch, how we check facts, and our affiliate disclosure.",
'''<h1>About and disclaimer</h1>
<div class="card"><h2 style="margin-top:0">What this site is</h2><p>Battery Rebate Watch is an independent Australian site that tracks home battery rebates in plain English. Every figure we publish links to its official source and shows the date we last checked it.</p></div>
<div class="card"><h2 style="margin-top:0">Not a government website</h2><p>We are <b>not</b> the Australian Government, the Clean Energy Regulator, DCCEEW or any state government, and we're not connected to them. For official information, go to the sources linked on each page.</p></div>
<div class="card"><h2 style="margin-top:0">General information only</h2><p>Everything here is general information, not financial, legal or product advice. It does not take your circumstances into account. Rebate amounts are estimates. Your actual discount depends on your installer, the STC price, your installation date and the rules in force at the time. Check with the official source and a qualified installer before you buy.</p></div>
<div class="card" id="affiliates"><h2 style="margin-top:0">Affiliate disclosure</h2><p>We plan to earn money through referral partners. If you request quotes through a partner link, we may be paid a fee at no cost to you. Partner links will always be clearly labelled. Payments never change the rebate figures we publish, and we will never publish made-up prices.</p></div>
<div class="card"><h2 style="margin-top:0">Corrections</h2><p>Spotted something out of date? A contact address will be added at launch.</p></div>''' + NEWS)

(root/"404.html").write_text((root/"about.html").read_text().replace("<h1>About and disclaimer</h1>","<h1>Page not found</h1><p><a href='index.html'>Go to the home page</a>.</p><h2>About this site</h2>",1))
print("pages built")
