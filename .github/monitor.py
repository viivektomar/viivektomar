"""Refresh public profile data using the GitHub CLI."""
import json
import re
import subprocess

from xml.sax.saxutils import escape

def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint]))

def refresh(svg):
    owner = "viivektomar"
    commits = api(f"search/commits?q=author:{owner}+is:public&sort=author-date&order=desc&per_page=50")
    if commits["incomplete_results"]:
        raise RuntimeError("Incomplete commit search")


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
    return svg
