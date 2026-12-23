"""Refresh public profile data using the GitHub CLI."""
import json
import re
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint]))

owner = "viivektomar"
commits = api(f"search/commits?q=author:{owner}+is:public&sort=author-date&order=desc&per_page=50")
prs = api(f"search/issues?q=author:{owner}+is:pr+is:merged+is:public&per_page=1")
if commits["incomplete_results"] or prs["incomplete_results"]:
    raise RuntimeError("GitHub search is incomplete")

stars = 0
page = 1
while True:
    repos = api(f"users/{owner}/repos?type=owner&per_page=100&page={page}")
    stars += sum(r["stargazers_count"] for r in repos if not r["private"] and not r["fork"])
    if len(repos) < 100:
        break
    page += 1

path = Path("assets/studio.svg")
svg = path.read_text()
seen = set()
for item in commits["items"]:
    repo = item["repository"]
    name = repo["name"]
    if repo["private"] or name in seen or name.lower() == owner:
        continue
    label = escape(item["sha"][:7] + " " + name[:21])
    pattern = rf'(<text id="commit{len(seen)}"[^>]*>)[^<]*'
    svg = re.sub(pattern, lambda match: match[1] + label, svg)
    seen.add(name)
    if len(seen) == 5:
        break
path.write_text(svg)

night = svg
for day, dark in {"1f2328":"f0f6fc", "59636e":"9198a1", "538476":"83c5ae",
                  "47759a":"101c34", "96becb":"243e5a", "ffe6b6":"657998",
                  "e2e9dc":"425974", "eaf1e4":"516c85", "7fa2b1":"425875",
                  "527889":"30455e", "325469":"22374a", "c6a47d":"98765d"}.items():
    night = night.replace("#"+day, "#"+dark)
Path("assets/studio-dark.svg").write_text(night)

def metric(n, label):
    return f"**{n:,}** {label}" + ("" if n == 1 else "s")

stats = " · ".join([metric(commits["total_count"], "public commit"),
                    metric(prs["total_count"], "merged PR"), metric(stars, "star") + " earned"])
readme = Path("README.md")
start, end = "<!-- stats -->", "<!-- /stats -->"
before, rest = readme.read_text().split(start)
_, after = rest.split(end)
readme.write_text(f"{before}{start}\n{stats}\n{end}{after}")
