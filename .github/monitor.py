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
if commits["incomplete_results"]:
    raise RuntimeError("Incomplete commit search")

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
