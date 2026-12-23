"""drive.py PART PARTS [LIMIT]: run one part of specs.jsonl, 40 chains per process, two processes at a time.
A process that dies or takes too long costs one chain, recorded as DIED; the rest go on."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
part, parts = int(sys.argv[1]), int(sys.argv[2])
rows = [json.loads(line) for line in open(os.path.join(HERE, os.environ.get("SPECS", "specs.jsonl")), encoding="utf-8")][part - 1::parts]
rows = rows[: int(sys.argv[3])] if len(sys.argv) > 3 else rows
os.makedirs("results", exist_ok=True)


def lines(path):
    return sum(1 for _ in open(path, encoding="utf-8")) if os.path.exists(path) else 0


def half(number):
    mine = rows[number::2]
    specs, out = f"part_{part}_{number}.jsonl", f"results/part_{part}_{number}.jsonl"
    with open(specs, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(row) + "\n" for row in mine)
    done = 0
    while done < len(mine):
        end = min(done + 40, len(mine))
        folder = os.path.abspath(f"work_{part}_{number}")
        os.makedirs(folder, exist_ok=True)
        why = ""
        try:
            p = subprocess.run([sys.executable, os.path.join(HERE, "run.py"), os.path.abspath(specs), str(done), str(end),
                                os.path.abspath(out)], cwd=folder, capture_output=True, text=True, timeout=900)
            why = f"exit {p.returncode}: {p.stderr[-600:]}"
        except subprocess.TimeoutExpired:
            why = "longer than 15 minutes for one group"
        now = lines(out)
        if now < end:
            row = mine[now]
            with open(out, "a", encoding="utf-8") as f:
                f.write(json.dumps({"res": "DIED", "msg": why, **{k: row[k] for k in
                        ("id", "kind", "table", "steps", "new", "eng", "R")}}) + "\n")
            now += 1
        done = now
        print(f"half {number}: {done} of {len(mine)}", flush=True)


with ThreadPoolExecutor(2) as pool:
    list(pool.map(half, range(2)))
