import json,sys,re,collections as C
R=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]; K=int(sys.argv[2]) if len(sys.argv)>2 else 12
print(len(R),C.Counter(r["res"] for r in R)); print(C.Counter((r["kind"],r["res"]) for r in R))
def show(name,L,key=lambda r:re.sub(r"[\d.]+","#",r.get("msg",""))[:80],k=K):
    print(f"\n## {name}: {len(L)}"); G=C.OrderedDict()
    for r in L: G.setdefault(key(r),[]).append(r)
    for m,v in sorted(G.items(),key=lambda x:-len(x[1]))[:k]: r=v[0]; print(f"{len(v):4} [{r['kind']}/{r['table']}/{r['eng']}] .{' .'.join(r['steps'])[:230]} at={r.get('at')} -> {r.get('msg','')[:230]!r} {r.get('reentry','')[:200]!r}")
show("CRASH/DIED/HARNESS",[r for r in R if r["res"] in("CRASH","DIED","HARNESS")])
show("start_again wrong",[r for r in R if "again" in r],lambda r:r["steps"][0])
show("re-entry differs",[r for r in R if "reentry" in r],lambda r:r["steps"][-1][:30]+r["steps"][0][:20])
P=C.defaultdict(dict)
for r in R: P[tuple(r["steps"])+(r["table"],)][r["eng"]]=r
D=[]
for v in P.values():
    if len(v)==2:
        a,b=v["normal"],v["fast"]
        if a["res"]!=b["res"] or a.get("val")!=b.get("val"): D.append(dict(b,msg=f"normal {a['res']} {a.get('msg','')[:80]} {a.get('val','')[:150]!r} || fast {b['res']} {b.get('msg','')[:80]} {b.get('val','')[:150]!r}"))
show("engines differ",D,lambda r:r["steps"][0].split("(")[0] if r["new"]!=r["steps"][0] else r["steps"][-1].split("(")[0],30)
S=[r for r in R if r["res"]=="STOP" and all(a=="OK" or a=="STOP" and r["kind"]=="chart" for a in r.get("alone",[]))]
show("late at save",[r for r in S if r["at"]=="save"],k=30); show("stop, parts fine alone",[r for r in S if r["at"]!="save" and "no step called" not in r["msg"]],k=45)
show("stop without code in the advice",[r for r in S if not re.search(r"\w\(|=",r["msg"])],k=25)
show("warnings leaking",[dict(r,msg=str(r["warn"])) for r in R if r.get("warn")])
