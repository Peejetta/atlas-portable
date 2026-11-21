"""
Second Hand Ledger - Mission 002 financial model for Concept A (Ownership Intelligence) and Concept B (Reseller Profit Intelligence).
Run: python3 financial_model.py   -> writes financial-model.csv (monthly), financial-model-unit-economics.csv, financial-model-arr-ladder.csv, financial-model-results.json

EVERY INPUT BELOW IS LABELLED:
  [FACT]  verified from a cited source this session (source in comment)
  [EST]   estimate derived from a cited figure
  [HYP]   hypothesis / placeholder - NOT evidence; to be replaced with experiment data
The output is a structural stress test. It is NOT evidence that A beats B or vice versa.
"""
import csv, json, math

# ---------- Payment / tax facts ----------
STRIPE_DOM_PCT, STRIPE_DOM_FIXED = 0.0165, 0.30   # [FACT] stripe.com/en-au/pricing fetched 2026-11-21: 1.65% + A$0.30 domestic cards
STRIPE_INT_PCT, STRIPE_INT_FIXED = 0.035, 0.30    # [FACT] same page: 3.5% + A$0.30 international cards ("lower pricing from 1 Apr 2027")
DISPUTE_FEE = 25.0                                 # [FACT] same page: A$25 per dispute received
INTL_SHARE = 0.05                                  # [HYP] share of buyers paying with international cards
GST_THRESHOLD = 75000.0                            # [FACT] ato.gov.au/business.gov.au: register at GST turnover >= A$75,000
REFUND_RATE = 0.05                                 # [HYP] share of first payments refunded (digital goods; unsourced)
DISPUTE_RATE = 0.003                               # [HYP] share of payments disputed
SUPPORT_MIN_PER_PAYER_YR = 5.0                     # [HYP] minutes of PJ time per active payer per year (ticket rate x handling time)
TIME_VALUE = 40.0                                  # [HYP] A$/hour value of PJ's time, used only in the 'time-adjusted' line
HOSTING_FIXED = 40.0                               # [HYP] A$/month from month 4 (free tiers assumed months 1-3)
HOSTING_PER_ACTIVE = 0.03                          # [HYP] A$/active payer/month (DB, email)
DOMAIN_MONTHLY = 25.0/12                           # [HYP] A$25/yr domain, unverified price
CPC = 1.47                                         # [FACT, third-party] rockingweb.com.au 2026-05-14: avg Meta ads CPC in Australia A$1.47
LANDING_RATE = 0.80                                # [HYP] share of paid clicks that become landing-page sessions
PAID_CPV_DOUBLE_AT = 2000.0                        # [HYP] monthly spend at which cost per visitor doubles (diminishing returns)

# ---------- Concepts ----------
EARLY_PRICE = {"A": 19.0, "B": 29.0}               # [FACT] set by PJ in Mission 002 brief (one-time early access)
SUB_PRICE   = {"A": 39.0, "B": 99.0}               # [HYP] post-validation annual price; A anchored on M001 (A$39.99/yr; competitors US$29.99/yr). B hypothesis only:
                                                   #       lower than M001's A$149 because eBay AU removed casual-seller transaction fees from 12 May 2026 (pages.ebay.com.au/free-selling-is-coming)
ELIGIBLE = {"A": 9.9e6, "B": 2.0e6}                # [EST] A: ~47% of ~21M AU adults resold (eBay/Deloitte Nov 2026; adults figure approximate/unverified). B: active+pro ~20% of resellers (M001 estimate; chart reading)

SC = {  # scenario parameters, all [HYP]
 "A": {
  "conservative": dict(comm_pool=150000, comm_rr=0.010, comm_ctr=0.03, seo_slope=20,  seo_cap=1500, paid=0,    ref=0.02, v2p=0.008, ret1=0.28, ret2=0.60),
  "base":         dict(comm_pool=150000, comm_rr=0.020, comm_ctr=0.03, seo_slope=60,  seo_cap=3000, paid=300,  ref=0.04, v2p=0.015, ret1=0.36, ret2=0.70),
  "optimistic":   dict(comm_pool=150000, comm_rr=0.030, comm_ctr=0.03, seo_slope=150, seo_cap=8000, paid=1000, ref=0.08, v2p=0.025, ret1=0.45, ret2=0.75)},
 "B": {
  "conservative": dict(comm_pool=60000,  comm_rr=0.010, comm_ctr=0.04, seo_slope=15,  seo_cap=1000, paid=0,    ref=0.02, v2p=0.006, ret1=0.30, ret2=0.60),
  "base":         dict(comm_pool=60000,  comm_rr=0.020, comm_ctr=0.04, seo_slope=40,  seo_cap=2000, paid=300,  ref=0.04, v2p=0.012, ret1=0.40, ret2=0.70),
  "optimistic":   dict(comm_pool=60000,  comm_rr=0.030, comm_ctr=0.04, seo_slope=100, seo_cap=5000, paid=1000, ref=0.08, v2p=0.020, ret1=0.55, ret2=0.75)},
}
CEILING_PEN = {"conservative": 0.005, "base": 0.01, "optimistic": 0.02}   # [HYP] max steady-state share of eligible pool that ever pays (revenue potential ceiling)
M = 36

def stripe_fee(price):
    dom = STRIPE_DOM_PCT*price + STRIPE_DOM_FIXED
    intl = STRIPE_INT_PCT*price + STRIPE_INT_FIXED
    return (1-INTL_SHARE)*dom + INTL_SHARE*intl

def unit_economics():
    rows = []
    for c in ("A", "B"):
        for label, price in (("early-access one-time", EARLY_PRICE[c]), ("annual subscription yr-1 (post-validation HYP)", SUB_PRICE[c])):
            fee = stripe_fee(price)
            refund_loss = REFUND_RATE*price                       # fee is NOT returned by Stripe on refund [FACT: pricing FAQ]
            dispute = DISPUTE_RATE*DISPUTE_FEE
            support_cash = 0.0
            net = price - refund_loss - fee - dispute
            support_hours = SUPPORT_MIN_PER_PAYER_YR/60
            time_adj = net - support_hours*TIME_VALUE
            cpv = CPC/LANDING_RATE
            rows.append(dict(concept=c, offer=label, price_aud=price, stripe_fee=round(fee,2), fee_pct_of_price=round(fee/price*100,1),
                refund_loss_expected=round(refund_loss,2), dispute_cost_expected=round(dispute,2), net_per_payer=round(net,2),
                support_hours=round(support_hours,3), net_time_adjusted=round(time_adj,2),
                paid_cost_per_visitor=round(cpv,2), breakeven_visitor_to_payer_conv_pct=round(cpv/net*100,1),
                cac_at_1_5pct_conv=round(cpv/0.015,0)))
    return rows

def run(concept, scen):
    p = SC[concept][scen]; price = SUB_PRICE[concept]
    remaining = p["comm_pool"]; new = [0.0]*(M+2); rows = []
    receipts_hist = []; gst_reg = False; cum_contrib = 0.0; cum_new = 0.0
    for m in range(1, M+1):
        reached = remaining*p["comm_rr"]; remaining -= reached
        v_comm = reached*p["comm_ctr"]
        v_seo = min(p["seo_cap"], p["seo_slope"]*(m-3)) if m >= 4 else 0.0
        spend = p["paid"] if m >= 4 else (75.0 if m == 2 else 0.0)  # A$75/concept experiment test in month 2 (only if PJ approves)
        v_paid = spend/((CPC/LANDING_RATE)*(1+spend/PAID_CPV_DOUBLE_AT)) if spend > 0 else 0.0
        active_prev = sum(new[c]*(1 if m-1-c < 12 else (p["ret1"] if m-1-c < 24 else p["ret1"]*p["ret2"])) for c in range(1, m) if m-1-c < 36)
        v_ref = p["ref"]*active_prev
        visitors = v_comm+v_seo+v_paid+v_ref
        newp = visitors*p["v2p"]; new[m] = newp; cum_new += newp
        ren = 0.0
        if m > 12: ren += new[m-12]*p["ret1"]
        if m > 24: ren += new[m-24]*p["ret1"]*p["ret2"]
        active = sum(new[c]*(1 if m-c < 12 else (p["ret1"] if m-c < 24 else p["ret1"]*p["ret2"])) for c in range(1, m+1) if m-c < 36)
        payments = newp+ren
        gross = payments*price                                   # GST-inclusive receipts
        receipts_hist.append(gross)
        if sum(receipts_hist[-12:]) >= GST_THRESHOLD: gst_reg = True
        revenue = gross/1.1 if gst_reg else gross                # [FACT rule] once registered, 1/11 of price is GST payable to ATO
        fees = payments*stripe_fee(price)
        refunds = newp*REFUND_RATE*price/(1.1 if gst_reg else 1)
        disputes = payments*DISPUTE_RATE*DISPUTE_FEE
        hosting = (HOSTING_FIXED if m >= 4 else 0)+HOSTING_PER_ACTIVE*active
        domain = DOMAIN_MONTHLY
        cogs = fees+refunds+disputes+hosting
        gross_margin = revenue-cogs
        contrib = gross_margin-spend-domain
        support_h = SUPPORT_MIN_PER_PAYER_YR/60*active/12
        cum_contrib += contrib
        paid_payers = v_paid*p["v2p"]
        rows.append(dict(concept=concept, scenario=scen, month=m, visitors_community=round(v_comm,1), visitors_seo=round(v_seo,1), visitors_paid=round(v_paid,1),
            visitors_referral=round(v_ref,1), new_payers=round(newp,2), renewals=round(ren,2), active_payers=round(active,1), arr=round(active*price,0),
            gst_registered=int(gst_reg), revenue=round(revenue,2), stripe_fees=round(fees,2), refunds=round(refunds,2), disputes=round(disputes,2),
            hosting=round(hosting,2), ad_spend=round(spend,2), domain=round(domain,2), gross_margin=round(gross_margin,2),
            contribution=round(contrib,2), cum_contribution=round(cum_contrib,2), support_hours=round(support_h,2),
            blended_cac=round(spend/newp,2) if newp > 0 and spend > 0 else 0, paid_cac=round(spend/paid_payers,2) if paid_payers > 0 else 0))
    return rows

def ltv(concept, scen):
    p = SC[concept][scen]; price = SUB_PRICE[concept]
    net_yr = price*(1-0) - stripe_fee(price) - DISPUTE_RATE*DISPUTE_FEE
    expected_years = 1 + p["ret1"] + p["ret1"]*p["ret2"]         # capped at 3 yrs (model horizon)
    first = net_yr - REFUND_RATE*price
    return round(first + (expected_years-1)*net_yr, 2), round(expected_years, 2)

if __name__ == "__main__":
    allrows = []; results = {}; ladder = []
    for c in ("A", "B"):
        for s in ("conservative", "base", "optimistic"):
            r = run(c, s); allrows += r; last = r[-1]
            l, ey = ltv(c, s)
            cap_payers = sum(x["new_payers"] for x in r)            # cumulative new payers in 36 months = acquisition capacity (modelled)
            results[f"{c}-{s}"] = dict(m36_active_payers=last["active_payers"], m36_arr=last["arr"], m36_monthly_contribution=last["contribution"],
                cum_new_payers_36m=round(cap_payers, 0), cum_contribution_36m=last["cum_contribution"], ltv_3yr_net=l, expected_paid_years=ey,
                first_gst_month=next((x["month"] for x in r if x["gst_registered"]), None),
                community_pool_remaining_pct=round(100*(1-(1-SC[c][s]["comm_rr"])**M), 1))
            price = SUB_PRICE[c]
            for tgt in (10_000, 100_000, 1_000_000, 5_000_000):
                need = math.ceil(tgt/price)
                ceiling = ELIGIBLE[c]*CEILING_PEN[s]
                ladder.append(dict(concept=c, scenario=s, target_arr=tgt, price=price, payers_needed=need,
                    revenue_ceiling_payers=round(ceiling), ceiling_arr=round(ceiling*price),
                    within_revenue_ceiling="yes" if need <= ceiling else "NO",
                    modelled_m36_active_payers=last["active_payers"],
                    within_36m_acquisition_capacity="yes" if need <= last["active_payers"] else "NO",
                    capacity_multiple_needed=round(need/max(last["active_payers"], 0.01), 1)))
    with open("financial-model.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(allrows[0].keys())); w.writeheader(); w.writerows(allrows)
    ue = unit_economics()
    with open("financial-model-unit-economics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ue[0].keys())); w.writeheader(); w.writerows(ue)
    with open("financial-model-arr-ladder.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ladder[0].keys())); w.writeheader(); w.writerows(ladder)
    json.dump(dict(results=results, unit_economics=ue), open("financial-model-results.json", "w"), indent=1)
    print(json.dumps(results, indent=1))
    for r in ue: print(r)

def sensitivity():
    """One-at-a-time sensitivities on the BASE scenario, month-36 ARR. Writes financial-model-sensitivity.csv"""
    import copy
    out = []
    for c in ("A", "B"):
        base = copy.deepcopy(SC[c]["base"])
        def arr(mod, price=None):
            global SUB_PRICE
            old = dict(SUB_PRICE)
            SC[c]["_tmp"] = {**base, **mod}
            if price: SUB_PRICE[c] = price
            r = run(c, "_tmp"); SUB_PRICE.update(old); del SC[c]["_tmp"]
            return r[-1]["arr"], r[-1]["active_payers"], r[-1]["cum_contribution"]
        cases = [("base", {}, None), ("SEO cap x0.5 (traffic is the biggest HYP)", dict(seo_cap=base["seo_cap"]*0.5, seo_slope=base["seo_slope"]*0.5), None),
                 ("visitor->payer conv x0.5", dict(v2p=base["v2p"]*0.5), None), ("visitor->payer conv x1.5", dict(v2p=base["v2p"]*1.5), None),
                 ("year-1 retention x0.7", dict(ret1=base["ret1"]*0.7), None), ("no paid ads", dict(paid=0), None),
                 ("community rr = 0 (rules block organic posting)", dict(comm_rr=0.0), None)]
        cases += [("price A$29", {}, 29.0), ("price A$59", {}, 59.0)] if c == "A" else [("price A$79", {}, 79.0), ("price A$149", {}, 149.0)]
        for name, mod, price in cases:
            a, p, cc = arr(mod, price)
            out.append(dict(concept=c, case=name, m36_arr=a, m36_active_payers=p, cum_contribution_36m=cc))
    with open("financial-model-sensitivity.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    return out

if __name__ == "__main__":
    for r in sensitivity(): print(r)
