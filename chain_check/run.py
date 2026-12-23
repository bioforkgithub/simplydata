"""run2.py specs start end out"""
import os; os.environ["SIMPLYDATA_NO_CITE_LIST"]="1"
import webbrowser; webbrowser.open=lambda *a,**k: False
import sys,json,io,time,contextlib,warnings,traceback,gc,tempfile,shutil
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np, pandas as pd, simplydata as sdata
from simplydata import _r; from simplydata._errors import SimplydataError
if os.environ.get("SIMPLYDATA_NO_R"): _r._STATE["error"]="R off"; _r._STATE["missing"]="R"
Table=type(sdata.get_example("marks")); from simplydata.chart import Chart; from simplydata.numbers.numbers import Numbers,NumberGrid
SD=(Table,Chart,Numbers,NumberGrid)
def quiet(): return contextlib.redirect_stdout(io.StringIO())
def begin(s):
    ns={"sdata":sdata,"np":np,"pd":pd,"plt":plt}; k=s["kind"]
    if k in("table","chart"): ns["table"]=sdata.table(sdata.get_example(s["table"]),fast=s["eng"]=="fast")
    if k=="chart": ns["chart"]=sdata.chart(ns["table"])
    ns["numbers"]=eval(s["start"].get("numbers") or "sdata.number_list(4, 8, 15, 16, 23, 42, 8, 3, 9, 12)",ns)
    ns["grid"]=eval(s["start"].get("grid") or "sdata.number_grid([[4, 1, 2], [1, 3, 0], [2, 0, 5]])",ns)
    if k=="grid": ns["numbers"]=ns["grid"]
    for l in s["setup"]: exec(l,ns)
    return ns[k],ns
def val(o):
    if isinstance(o,Table): return o.as_pandas().reset_index(drop=True).to_csv(index=False,float_format="%.7g")
    if isinstance(o,Chart):
        try: return "chart:"+val(o.get_numbers_drawn())
        except SimplydataError: return "chart"
    if isinstance(o,(Numbers,NumberGrid)): return repr(np.round(np.asarray(o.as_numpy(),dtype=object if o.as_numpy().dtype.kind not in "fiu" else None),7).tolist() if o.as_numpy().dtype.kind in "fiu" else o.as_numpy().tolist())
    return str(o)[:3000]
def run(s,steps):
    at=-1; tmp=tempfile.mkdtemp(dir=WORK); os.chdir(tmp); so=io.StringIO()
    try:
        with contextlib.redirect_stdout(so),contextlib.redirect_stderr(so),warnings.catch_warnings(record=True) as wl:
            warnings.simplefilter("always"); cur,ns=begin(s); start=cur; v0=val(cur) if isinstance(cur,(Table,Numbers,NumberGrid)) else None; so.truncate(0); so.seek(0); wl.clear(); pre=None
            for at,c in enumerate(steps):
                if not isinstance(cur,SD): return {"res":"END","at":at,"msg":type(cur).__name__}
                if at==len(steps)-1 and at and isinstance(cur,Table): pre=(cur.as_pandas().copy(),cur is start)
                if at and type(cur).__name__!=kind0 and not hasattr(type(cur),c.split("(")[0]): return {"res":"END","at":at,"msg":"other kind "+type(cur).__name__}
                kind0=type(cur).__name__
                ns["__o"]=cur; r=eval("__o."+c,ns); cur=r if r is not None else cur; none=r is None
            if isinstance(cur,Chart): at="save"; cur.save("c.png")
            out=so.getvalue()[:1500]; w=[str(x.message)[:200] for x in wl][:3]
            at="val"; v=val(cur); d={"res":"OK","val":v,"out":out,"warn":w}
            if steps[-1]=="start_again()" and cur is start and v0 is not None and v!=v0: d["again"]=v0[:300]
            if pre is not None and not steps[-1].startswith(("start_again","undo","redo","show_steps","find_memory","save")):
                f=sdata.table(pre[0],fast=s["eng"]=="fast"); ns["__o"]=f; at="reentry"
                try:
                    r2=eval("__o."+steps[-1],ns); v2=val(r2 if r2 is not None else f)
                    if v2!=v: d["reentry"]=v2[:600]
                except Exception as e: d["reentry"]=f"{type(e).__name__}: {e}"[:500]
        return d
    except SimplydataError as e: return {"res":"RMISS" if type(e).__name__=="RMissing" else "STOP","at":at,"msg":str(e)[:900]}
    except Exception as e: return {"res":"HARNESS" if at==-1 or isinstance(e,NameError) else "CRASH","at":at,"msg":f"{type(e).__name__}: {e}"[:500],"tb":traceback.format_exc()[-1200:]}
    finally: plt.close("all"); os.chdir(WORK); shutil.rmtree(tmp,ignore_errors=True)
WORK=os.path.abspath("chain_work"); os.makedirs(WORK,exist_ok=True)
specs=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")][int(sys.argv[2]):int(sys.argv[3])]
alone={}
with open(sys.argv[4],"a",encoding="utf-8") as f:
    for n,s in enumerate(specs):
        t=time.time(); r=run(s,s["steps"]); r["t"]=round(time.time()-t,2)
        if r["res"] in("STOP","CRASH") and len(s["steps"])>1: r["alone"]=[run(s,[c])["res"] for c in s["steps"]]
        r.update({k:s[k] for k in("id","kind","table","steps","new","eng","R")}); f.write(json.dumps(r)+"\n"); f.flush()
        if n%10==9: gc.collect()
