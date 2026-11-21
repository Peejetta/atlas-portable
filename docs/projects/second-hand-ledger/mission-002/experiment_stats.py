"""Statistics helpers for the SHL 30-day experiment. Pure python (math only). Run: python3 experiment_stats.py"""
import math, csv

Z = 1.959964  # 95% two-sided

def wilson(k, n, z=Z):
    if n == 0: return (0.0, 1.0)
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (max(0.0, c-h), min(1.0, c+h))

def binom_pmf(k, n, p):
    return math.comb(n, k) * (p**k) * ((1-p)**(n-k))

def binom_sf(k, n, p):  # P(X >= k)
    return sum(binom_pmf(i, n, p) for i in range(k, n+1))

def mde_two_prop(p1, n, alpha_z=Z, power_z=0.8416):
    """Smallest p2 > p1 detectable with n per arm (normal approx, two-sided alpha .05, 80% power), by search."""
    p2 = p1
    while p2 < 1:
        p2 += 0.0005
        pbar = (p1+p2)/2
        se0 = math.sqrt(2*pbar*(1-pbar)/n)
        se1 = math.sqrt(p1*(1-p1)/n + p2*(1-p2)/n)
        if (p2-p1) >= alpha_z*se0 + power_z*se1:
            return p2
    return 1.0

def fisher_p(a, n1, b, n2):
    """two-sided Fisher exact p for a/n1 vs b/n2 (sum of probs <= observed)."""
    k = a + b; N = n1 + n2
    def hyp(x): return math.comb(n1, x)*math.comb(n2, k-x)/math.comb(N, k)
    lo, hi = max(0, k-n2), min(k, n1)
    obs = hyp(a)
    return sum(hyp(x) for x in range(lo, hi+1) if hyp(x) <= obs + 1e-12)

def n_for_ci_halfwidth(p, hw, z=Z):
    return math.ceil(z*z*p*(1-p)/(hw*hw))

if __name__ == "__main__":
    out = []
    print("== Wilson 95% intervals at n=150 visitors (denominator = visitors) ==")
    for name, p in [("calculator start 35%", .35), ("registration 8%", .08), ("paid 1.5%", .015)]:
        for n in (150, 300):
            k = round(p*n)
            lo, hi = wilson(k, n)
            print(f"{name:24s} n={n:4d} k={k:3d}  obs={k/n:5.1%}  CI=[{lo:5.1%}, {hi:5.1%}]")
            out.append((name, n, k, round(k/n,4), round(lo,4), round(hi,4)))
    print("\n== Zero / low paid counts (denominator = visitors) ==")
    for n in (150, 300):
        for k in (0, 1, 2, 3, 4, 5):
            lo, hi = wilson(k, n)
            print(f"paid k={k} of n={n}: obs={k/n:5.2%} CI=[{lo:5.2%}, {hi:5.2%}]")
            out.append((f"paid k={k}", n, k, round(k/n,4), round(lo,4), round(hi,4)))
    print("\n== P(observe >= k payers | true conversion p), n=150 ==")
    for p in (0.005, 0.01, 0.015, 0.02, 0.03, 0.05):
        print(f"p={p:.3f}: E[k]={150*p:.2f}  P(k>=1)={binom_sf(1,150,p):.2f}  P(k>=3)={binom_sf(3,150,p):.2f}  P(k>=5)={binom_sf(5,150,p):.2f}  P(k=0)={binom_pmf(0,150,p):.2f}")
    print("\n== Minimum detectable difference between arms, n=150 per arm, alpha .05, power .80 ==")
    for p1 in (0.01, 0.015, 0.03, 0.08, 0.20, 0.35, 0.50):
        for n in (150, 300, 600):
            p2 = mde_two_prop(p1, n)
            print(f"baseline {p1:5.1%} n={n:3d}/arm -> detectable arm B {p2:5.1%} (abs diff {p2-p1:5.1%})")
            out.append((f"MDE baseline {p1}", n, "", round(p1,4), round(p2,4), round(p2-p1,4)))
    print("\n== Fisher exact examples (two arms, n=150 each) ==")
    for a, b in [(3, 0), (5, 1), (6, 2), (4, 4), (10, 4), (52, 38), (12, 4), (30, 15), (45, 30)]:
        print(f"{a}/150 vs {b}/150: p={fisher_p(a,150,b,150):.3f}")
    print("\n== Sample needed for +/-5pp and +/-3pp 95% half-width on a rate ==")
    for p in (0.08, 0.20, 0.35):
        print(f"p={p:.0%}: +/-5pp needs n={n_for_ci_halfwidth(p,.05)}, +/-3pp needs n={n_for_ci_halfwidth(p,.03)}")
    with open("experiment-stats-output.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["item", "n", "k", "observed_or_baseline", "ci_low_or_detectable", "ci_high_or_diff"]); w.writerows(out)
