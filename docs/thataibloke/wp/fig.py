import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
x=[1e17,3.16e17,1e18,3.16e18,1e19]
s={"2025 recipe + 2025 data":[0.38,0.39,0.41,0.43,0.46],
"2019 recipe + 2025 data":[0.38,0.38,0.40,0.42,0.44],
"2025 recipe + 2019 data":[0.36,0.37,0.38,0.40,0.42],
"2019 recipe + 2019 data":[0.37,0.37,0.38,0.39,0.40]}
st={"2025 recipe + 2025 data":("#1f4e79","-","o"),"2019 recipe + 2025 data":("#2e86c1","--","s"),
"2025 recipe + 2019 data":("#c0392b","-","^"),"2019 recipe + 2019 data":("#7f8c8d","--","D")}
plt.rcParams["font.family"]="Liberation Sans"
fig,ax=plt.subplots(figsize=(6.5,3.9),dpi=200)
for k,v in s.items():
    c,ls,m=st[k]; ax.plot(x,v,color=c,ls=ls,marker=m,lw=1.8,ms=5,label=k)
ax.set_xscale("log"); ax.set_xticks(x); ax.set_xticklabels(["1e17","3.16e17","1e18","3.16e18","1e19"])
ax.minorticks_off()
ax.set_xlabel("Training compute (FLOPs)"); ax.set_ylabel("OLMES score")
ax.set_ylim(0.35,0.47); ax.grid(alpha=0.3); ax.spines[["top","right"]].set_visible(False)
ax.legend(frameon=False,fontsize=8.5,loc="upper left")
fig.tight_layout(); fig.savefig("fig1.png")
