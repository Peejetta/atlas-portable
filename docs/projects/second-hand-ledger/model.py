"""Second Hand Ledger - 36-month consumer subscription model. ALL INPUTS ARE ESTIMATES/HYPOTHESES unless noted."""
import csv, json
PRICE_INC_GST = 39.99            # A$/yr assumed price (competitors list US$5.99-29.99/yr)
PRICE_EX_GST  = PRICE_INC_GST/1.1
STORE_FEE = 0.15                 # Apple/Google Small Business Program rate (published, secondary sources)
RC_FEE = 0.01                    # RevenueCat 1% of tracked revenue above US$2.5k MTR (secondary source)
NET_PER_SUB_YR = PRICE_EX_GST*(1-STORE_FEE)*(1-RC_FEE)
def tax(p):  # AU resident 2026-27 incl 2% Medicare, simplified (no offsets)
    if p<=0: return 0
    t=0
    br=[(18200,0),(45000,.15),(135000,.30),(190000,.37),(1e12,.45)]
    prev=0
    for lim,r in br:
        if p>prev: t+=(min(p,lim)-prev)*r
        prev=lim
    return t+0.02*p
SC = {
 'conservative': dict(org0=150, g=0.04, cap=900,  conv=0.012, act=0.30, ret1=0.28, ret2=0.60, paid_budget=0,   cpi=4.0, ai_per_act=0.15, comps_api=0),
 'base':         dict(org0=400, g=0.06, cap=3000, conv=0.020, act=0.40, ret1=0.36, ret2=0.70, paid_budget=400, cpi=3.0, ai_per_act=0.15, comps_api=120),
 'optimistic':   dict(org0=900, g=0.08, cap=9000, conv=0.035, act=0.50, ret1=0.45, ret2=0.75, paid_budget=1200,cpi=2.5, ai_per_act=0.15, comps_api=120),
}
M=36
out={}
for name,s in SC.items():
    cohorts=[0]*(M+1)  # new payers per month (annual plan paid upfront)
    rows=[]; cum=0; cash=0; first_be=None; first_5k=None
    inst_cum=0
    for m in range(1,M+1):
        org=min(s['cap'], s['org0']*(1+s['g'])**(m-1))
        pb = s['paid_budget'] if m>=4 else 0
        paid=pb/s['cpi']
        installs=org+paid
        new_pay=installs*s['conv']
        cohorts[m]=new_pay
        # renewals
        ren=0
        if m>12: ren+=cohorts[m-12]*s['ret1']
        if m>24: ren+=cohorts[m-24]*s['ret1']*s['ret2']
        if m>36: pass
        # active subs: count cohorts within active years
        active=0
        for c in range(1,m+1):
            age=m-c
            if age<12: active+=cohorts[c]
            elif age<24: active+=cohorts[c]*s['ret1']
            elif age<36: active+=cohorts[c]*s['ret1']*s['ret2']
        # cash receipts this month (annual upfront) incl renewals
        gross_ex_gst=(new_pay+ren)*PRICE_EX_GST
        mrr=active*PRICE_EX_GST/12
        net_rev=(new_pay+ren)*NET_PER_SUB_YR   # cash basis net of store+RC
        activated=installs*s['act']
        mau=sum(0 for _ in [0])  # not used
        costs=dict(
          apple_dev=149/12, domain_tools=60, hosting=(0 if m<3 else 40)+0.02*active*0+0.05*activated*3,
          ai=s['ai_per_act']*activated, comps=(s['comps_api'] if m>=6 else 0),
          support=0.15*new_pay*0+0.4*active/12*0+ (0.25*active/12), # A$ cost/ticket allowances (est.)
          marketing=pb, misc=30)
        opex=sum(costs.values())
        gm_cost=costs['hosting']+costs['ai']+costs['comps']+costs['support']
        gross_profit=net_rev-gm_cost
        contrib=gross_profit-pb
        profit_pre_tax=net_rev-opex
        cash+=profit_pre_tax
        rows.append(dict(month=m,installs=round(installs),new_payers=round(new_pay,1),active_subs=round(active),
            mrr_ex_gst=round(mrr),arr_ex_gst=round(mrr*12),cash_receipts_net=round(net_rev),
            cogs=round(gm_cost),marketing=round(pb),opex_total=round(opex),
            gross_margin_pct=round(100*gross_profit/net_rev,1) if net_rev>0 else 0,
            contribution=round(contrib),profit_pre_tax=round(profit_pre_tax),cum_cash=round(cash)))
        if first_be is None and profit_pre_tax>0 and m>3: first_be=m
    # rolling 12m profit to compute months to A$5k/month profit (A$60k/yr pre-tax)
    r12=[sum(r['profit_pre_tax'] for r in rows[max(0,i-11):i+1]) for i in range(M)]
    m5k=next((i+1 for i in range(M) if rows[i]['profit_pre_tax']>=5000),None)
    # LTV
    ret1,ret2=s['ret1'],s['ret2']
    yrs=1+ret1/(1-ret2)  # years of paying: yr1 + ret1*(1+ret2+ret2^2..)
    ltv_net=NET_PER_SUB_YR*yrs
    cac_paid=(s['cpi']/s['conv']) if s['paid_budget'] else None
    maxcpi=ltv_net*s['conv']
    # blended CAC
    tot_mkt=sum(r['marketing'] for r in rows); tot_new=sum(r['new_payers'] for r in rows)
    out[name]=dict(rows=rows, first_profit_month=first_be, month_5k=m5k, ltv_net=round(ltv_net,2), yrs=round(yrs,2),
        cac_paid_install_to_payer=round(cac_paid,0) if cac_paid else None, max_cpi_for_ltv_cac_3=round(ltv_net*s['conv']/3,2),
        blended_cac=round(tot_mkt/tot_new,1) if tot_new else None,
        payback_months_paid=None if not cac_paid else round(cac_paid/(NET_PER_SUB_YR/12),0),
        m36=rows[-1], y1_profit=sum(r['profit_pre_tax'] for r in rows[:12]), y2_profit=sum(r['profit_pre_tax'] for r in rows[12:24]), y3_profit=sum(r['profit_pre_tax'] for r in rows[24:]),
        y3_tax=round(tax(sum(r['profit_pre_tax'] for r in rows[24:]))), trough_cash=min(r['cum_cash'] for r in rows),
        y1_rev=sum(r['cash_receipts_net'] for r in rows[:12]), y2_rev=sum(r['cash_receipts_net'] for r in rows[12:24]), y3_rev=sum(r['cash_receipts_net'] for r in rows[24:]))
    with open(f'financial-model-{name}.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump({k:{kk:vv for kk,vv in v.items() if kk!='rows'} for k,v in out.items()},open('model-summary.json','w'),indent=1)
print('net per sub/yr',round(NET_PER_SUB_YR,2),'ex-GST price',round(PRICE_EX_GST,2))
for k,v in out.items():
    print(k,{kk:vv for kk,vv in v.items() if kk!='rows'})
# milestones
print('--- milestones (subscribers needed) ---')
for arr in [1e5,5e5,1e6,5e6,1e7]:
    print(int(arr),'payers@A$39.99 inc GST (ARR ex-GST):',round(arr/PRICE_EX_GST), ' installs@2% conv:',round(arr/PRICE_EX_GST/0.02), ' B2B@A$6k ACV:',round(arr/6000),' reseller@A$149/yr:',round(arr/(149/1.1)))
