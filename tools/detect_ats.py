"""For each candidate careers page, fetch it (and a few linked job pages) and report which hiring system it uses."""
import csv, re, sys
from pathlib import Path
from urllib.parse import urljoin
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scrape import S, TIMEOUT
root = Path(__file__).resolve().parent.parent
PAT = re.compile(r"https?://[^\s\"'<>]*(?:myworkdayjobs\.com|icims\.com|greenhouse\.io|ultipro\.com|ukg\.net|paylocity\.com|dayforcehcm\.com|jobvite\.com|oraclecloud\.com|workforcenow\.adp\.com|myjobs\.adp\.com|smartrecruiters\.com|successfactors\.(?:com|eu)|jobs\.sap\.com|taleo\.net|phenompeople\.com|applytojob\.com|bamboohr\.com|lever\.co|paycomonline\.net|recruitingbypaycor\.com|ashbyhq\.com|workable\.com|paradox\.ai|eightfold\.ai|avature\.net|jibeapply\.com|cdn-jibe|tmp\.com|radancy|clearcompany\.com|hrmdirect\.com|breezy\.hr|careerplug\.com|isolvedhire\.com|rippling\.com|brassring\.com|ttcportals\.com|teamtailor\.com|applicantpro\.com|hireology\.com|csod\.com|cornerstoneondemand)[^\s\"'<>]*", re.I)
out = []
for r in csv.DictReader((root / "tools" / "candidates.csv").open()):
    url = r["url"]
    try:
        resp = S.get(url, timeout=TIMEOUT, headers={"Accept": "text/html,*/*;q=0.8"})
        body = resp.text
        hits = sorted(set(m.rstrip('\\);,') for m in PAT.findall(body)))[:12]
        out.append(f"=== {r['employer']}\nurl {url}\nstatus {resp.status_code} final {resp.url} len {len(body)}\n")
        if re.search(r"phenom|ph-page|phApp", body): out.append("SIGNS: phenom\n")
        if re.search(r"tmp\.com|radancy|data-org-id|search-jobs/results", body): out.append("SIGNS: radancy\n")
        if "jibe" in body.lower(): out.append("SIGNS: jibe\n")
        if "/api/jobs" in body: out.append("SIGNS: /api/jobs\n")
        for h in hits: out.append(f"  ats: {h[:220]}\n")
        if not hits:
            links = sorted(set(l for l in re.findall(r'href="([^"]+)"', body) if re.search(r"job|career|apply|opening|position|join", l, re.I)))[:15]
            for l in links: out.append(f"  link: {urljoin(resp.url, l)[:200]}\n")
    except Exception as e:
        out.append(f"=== {r['employer']}\nurl {url}\nERROR {str(e)[:200]}\n")
(root / "data" / "detect.txt").write_text("".join(out))
