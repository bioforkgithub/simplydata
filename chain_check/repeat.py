"""repeat.py PART PARTS OUT: run each word alone five times from a fresh start; record the words whose answer changes."""
import json, os, re, sys
out = os.path.abspath(sys.argv[3]); here = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(here, "solo.jsonl"), encoding="utf-8")][int(sys.argv[1]) - 1::int(sys.argv[2])]
open("none.jsonl", "w").close(); sys.argv = ["run.py", "none.jsonl", "0", "0", "none.out"]
exec(compile(open(os.path.join(here, "run.py"), encoding="utf-8").read(), "run.py", "exec"))
KEEP = ("res", "msg", "val", "out")
with open(out, "w", encoding="utf-8") as f:
    for s in rows:
        got = [{k: re.sub(r"\S*chain_work\S*", "FOLDER", str(r.get(k))) for k in KEEP} for r in (run(s, s["steps"]) for _ in range(5))]
        f.write(json.dumps({"id": s["id"], "steps": s["steps"], "table": s["table"], "res": got[0]["res"], "same": all(g == got[0] for g in got),
                            "runs": [] if all(g == got[0] for g in got) else got}) + "\n"); f.flush()
