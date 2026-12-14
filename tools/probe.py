"""Run a scraper adapter on each line of tools/probe.txt (system,url) and report how many jobs, how many
place in the US, and samples. system 'raw' saves what the page sends instead."""
import re, sys, time, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scrape
from places import Placer, norm_state
root = Path(__file__).resolve().parent.parent
lines = [l for l in (root / "tools" / "probe.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]

def run(line):
    system, url = [x.strip() for x in line.split(",", 1)]
    t = time.time()
    out = [f"=== {system} {url}\n"]
    try:
        if system == "pxtest":
            import json as _j
            def first(u):
                b = scrape.S.get(u, timeout=30, headers=scrape.HTML).text
                m = re.search(r"window\.__PRELOAD_STATE__\s*=\s*", b)
                if not m: return "no state"
                d = _j.JSONDecoder().raw_decode(b, m.end())[0].get("jobSearch") or {}
                js = d.get("jobs") or []
                return f"{len(js)} jobs, first {js[0].get('reference') if js else None}, params {d.get('params')}"
            for v in ["", "?page=2", "?p=2", "?pg=2", "?pageNumber=2", "?from=10", "?start=10", "?offset=10", "/page/2", "?page=1&size=100", "?limit=100", "?perPage=100"]:
                out.append(f"  {v or '(base)'}: {first(url.rstrip('/') + v)}\n")
            return "".join(out)
        if system == "raw":
            url, _, marker = url.partition("|")
            r = scrape.S.get(url, timeout=30, headers=scrape.HTML)
            b = r.text
            out.append(f"status {r.status_code} final {r.url} len {len(b)}\n")
            for pat in [r'application/ld\+json', r'/api/[a-z0-9/_-]+', r'"jobs?"\s*:', r'/job[s]?/[A-Za-z0-9_-]{4,}', r'href="[^"]*(?:job|career|apply)[^"]*"']:
                ms = list(re.finditer(pat, b, re.I))
                out.append(f"  {pat}: {len(ms)} {sorted(set(m.group(0) for m in ms))[:8]}\n")
            if marker:
                for m in list(re.finditer(re.escape(marker), b))[:2]:
                    out.append("--- at marker\n" + b[max(0, m.start() - 300):m.start() + 2500] + "\n")
            else:
                m = re.search(r'/jobs?/[A-Za-z0-9_-]{4,}|"title"\s*:', b)
                i = max(0, (m.start() if m else len(b)//3) - 600)
                out.append(b[i:i + 1600] + "\n")
            return "".join(out)
        got = []
        for j in scrape.ADAPTERS[system](url):
            got.append(j)
            if time.time() - t > 240: out.append("  (stopped at 4 min)\n"); break
        sts = {}
        for j in got:
            s = norm_state(j["_st"]) or "?"
            sts[s] = sts.get(s, 0) + 1
        out.append(f"{len(got)} jobs in {time.time()-t:.0f}s; states: {sorted(sts.items(), key=lambda x:-x[1])[:12]}\n")
        for j in got[:5] + got[-3:]:
            out.append(f"  {j['title']} | {j['_loc']} | {j['_st']} | {j['url'][:110]}\n")
    except Exception as e:
        out.append(f"ERROR {type(e).__name__}: {str(e)[:300]}\n")
    return "".join(out)

with ThreadPoolExecutor(8) as pool:
    res = list(pool.map(run, lines))
(root / "data" / "probe.txt").write_text("".join(res))
