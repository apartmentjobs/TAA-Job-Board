"""Make a page for each market in markets.json (e.g. northcarolina/index.html).

Each one is a copy of the main index.html with <base href="../"> added, so it uses the same
files as the main page and picks its market from its own address. Run this after changing
index.html or markets.json (the daily GitHub job runs it too)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
page = (ROOT / "index.html").read_text()
markets = json.loads((ROOT / "markets.json").read_text())["markets"]
for m in markets:
    title = f"{m['name']} Apartment Jobs | Entryway"
    out = page.replace("<head>", '<head>\n<base href="../">', 1)
    out = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", out, count=1)
    out = re.sub(r'(<meta property="og:title" content=")[^"]*', rf"\g<1>{title}", out, count=1)
    # Start with this market's logo so the national one doesn't flash first.
    out = out.replace('src="logos/national.png"', f'src="logos/{m["slug"]}.png"', 1)
    out = out.replace('alt="Entryway"></a>', f'alt="Entryway {m["name"]}"></a>', 1)
    out = out.replace('<a class="logo" id="logoLink" href="./">', f'<a class="logo" id="logoLink" href="{m["slug"]}/">', 1)
    d = ROOT / m["slug"]
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(out)
print(f"Wrote {len(markets)} market pages.")
