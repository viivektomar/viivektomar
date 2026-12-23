import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

path = Path("assets/studio.svg")
svg = path.read_text()
seen = set()
for item in json.load(sys.stdin)["items"]:
    repo = item["repository"]
    name = repo["name"]
    if repo["private"] or name in seen or name.lower() == "viivektomar":
        continue
    label = escape(item["sha"][:7] + " " + name[:21])
    pattern = rf'(<text id="commit{len(seen)}"[^>]*>)[^<]*'
    svg = re.sub(pattern, lambda match: match[1] + label, svg)
    seen.add(name)
    if len(seen) == 5:
        break
if len(seen) == 5:
    path.write_text(svg)
