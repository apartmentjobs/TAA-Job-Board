"""Run a scraper adapter on each line of tools/probe.txt (system,url) and report how many jobs and sample locations."""
import sys, time, traceback, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scrape
root = Path(__file__).resolve().parent.parent
src = root / "tools" / "probe.txt"
out = []
if src.exists():
    for line in src.read_text().splitlines():
        if not line.strip() or line.startswith("#"): continue
        system, url = line.split(",", 1)
        t = time.time()
        try:
            got = []
            for j in scrape.ADAPTERS[system](url.strip()):
                got.append(j)
                if len(got) >= 300 or time.time() - t > 120: break
            out.append(f"=== {system} {url}\n{len(got)} jobs in {time.time()-t:.0f}s\n")
            for j in got[:6]: out.append(f"  {j['title']} | {j['_loc']} | {j['_st']}\n")
        except Exception as e:
            out.append(f"=== {system} {url}\nERROR {type(e).__name__}: {str(e)[:300]}\n")
(root / "data" / "probe.txt").write_text("".join(out))
