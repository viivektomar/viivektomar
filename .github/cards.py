"""Generate the profile panels from public GitHub data."""
from seasons import scene, make, TOYS
from monitor import refresh
from zoneinfo import ZoneInfo
from campfire import campfire
import json
import subprocess
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from xml.sax.saxutils import escape


def query(fields):
    q = 'query { user(login:"viivektomar") {' + fields + '} }'
    result = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + q])
    return json.loads(result)["data"]["user"]


def history(start, today):
    days = {}
    for year in range(start.year, today.year + 1):
        until = min(date(year, 12, 31), today)
        data = query(f'contributionsCollection(from:"{year}-01-01T00:00:00Z",to:"{until}T23:59:59Z")'
                     '{contributionCalendar{weeks{contributionDays{date contributionCount}}}}')
        for week in data["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for entry in week["contributionDays"]:
                d = date.fromisoformat(entry["date"])
                if start <= d <= today and d.year == year:
                    days[d] = entry["contributionCount"]
    return days


def streaks(days, today):
    best = current = (0, None, None)
    one = timedelta(days=1)
    for d in sorted(days):
        if not days[d]:
            continue
        if current[2] == d - one:
            current = (current[0] + 1, current[1], d)
        else:
            current = (1, d, d)
        if current[0] >= best[0]:
            best = current
    if not current[2] or current[2] < today - one:
        current = (0, None, None)
    return current, best


def profile(today):
    user = query('createdAt followers{totalCount} repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}')
    start = date.fromisoformat(user["createdAt"][:10])
    days = history(start, today)
    current, best = streaks(days, today)
    counts = Counter()
    stars = 0
    cursor = 'null'
    while True:
        repos = query('repositories(first:50,privacy:PUBLIC,isFork:false,ownerAffiliations:OWNER,after:' + cursor +
                      '){pageInfo{endCursor hasNextPage} nodes{stargazerCount languages(first:100){edges{size node{name}}}}}')["repositories"]
        for repo in repos["nodes"]:
            stars += repo["stargazerCount"]
            for edge in repo["languages"]["edges"]:
                counts[edge["node"]["name"]] += edge["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = json.dumps(repos["pageInfo"]["endCursor"])
    return user["followers"]["totalCount"], user["repositories"]["totalCount"], stars, start, sum(days.values()), current, best, counts


# Each glyph uses seven five-bit rows.
font = dict(zip(">ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", [
    "08040201020408","0e11111f111111","1e11111e11111e","0f10101010100f","1e11111111111e",
    "1f10101e10101f","1f10101e101010","0f10101711110f","1111111f111111","1f04040404041f",
    "0702020212120c","11121418141211","1010101010101f","111b1515111111","11191513111111",
    "0e11111111110e","1e11111e101010","0e11111115120d","1e11111e141211","0f10100e01011e",
    "1f040404040404","1111111111110e","11111111110a04","1111111515150a","11110a040a1111",
    "11110a04040404","1f01020408101f","0e11111111110e","040c040404040e","0e11010204081f",
    "1e01010e01011e","02060a121f0202","1f10101e01011e","0e10101e11110e","1f010204080808",
    "0e11110e11110e","0e11110f01010e"]))


def pixels(x, y, label, scale, color):
    path = []
    for i, char in enumerate(label):
        if char == ' ':
            continue
        for j, row in enumerate(bytes.fromhex(font[char])):
            for k in range(5):
                if row & (16 >> k):
                    path.append(f'M{i*6+k} {j}h1v1h-1z')
    return f'<path transform="translate({x} {y}) scale({scale})" fill="{color}" d="{"".join(path)}"/>'


def render(data, dark, template, season, period):
    followers, repos, stars, start, total, current, best, counts = data
    bg, border, fg, muted, accent = (
        ("#161b22","#30363d","#f0f6fc","#a6b0bc","#96becb") if dark else
        ("#f6f8fa","#d1d9e0","#1f2328","#59636e","#396583"))
    outputs = []
    def title(label, height):
        return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" width="960" height="{height}" font-family="Arial, sans-serif">',
                f'<rect x="1" y="1" width="958" height="{height-2}" rx="14" fill="{bg}" stroke="{border}"/>',
                pixels(32, 28, '> '+label, 2.3, accent)]

    def text(x, y, value, size=18, color=fg, weight=400, anchor='start'):
        box.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>')

    def save(name, alt):
        filename = name + ('-dark' if dark else '') + '.svg'
        Path('assets', filename).write_text('\n'.join(box + ['</svg>\n']))
        outputs.append((name,alt))

    box = title("ABOUT ME", 166)
    bio = 'I build AI agents and search tools in Python. Right now I’m working on Ragline,'
    detail = 'which lets you search documents and check each answer against the original page.'
    text(32, 81, bio, 21)
    text(32, 109, detail, 21)
    meta = f'{followers} followers   ·   {repos} public repositories   ·   ★ {stars} star' + ('s' if stars != 1 else '')
    text(32, 142, meta, 17, muted)
    save('studio-about',f'About me. {bio} {detail} {meta}')

    suffix = '-dark' if dark else ''
    studio, rooftop = make(template, season, period, dark)
    Path(f'assets/studio{suffix}.svg').write_text(studio)
    Path(f'assets/chase{suffix}.svg').write_text(rooftop + '\n')
    outputs.append(('chase', f'The studio cat chases {TOYS[season]} across the rooftops.'))

    box = title("GITHUB STATS", 236)
    box.append(f'<path stroke="{border}" d="M559 26v184M183 87v105M374 87v105"/>')
    def dates(streak):
        _, a, b = streak
        if not a:
            return 'No active streak'
        if a == b:
            return a.strftime('%b %d, %Y')
        if a.year == b.year and a.month == b.month:
            return f'{a:%b} {a.day}–{b.day}, {b.year}'
        return f'{a:%b %d} – {b:%b %d}'
    captions = []
    for x,n,label,period in [(93,total,'Contributions',start.strftime('Since %b %Y')),
                             (279,current[0],'Current streak',dates(current)),
                             (466,best[0],'Longest streak',dates(best))]:
        color = accent if x == 279 else fg
        digits = len(str(n))*6-1
        extra = 60 if label == 'Current streak' else 0
        scale = min(5, (160-extra)/digits)
        left = x-(digits*scale+extra)/2
        box.append(pixels(left,107.5-3.5*scale,str(n),scale,color))
        if extra:
            box.append(campfire(n, left+digits*scale+32))
        text(x,159,label,19,fg,600,'middle')
        text(x,187,period,15,muted,400,'middle')
        captions.append(f'{label} {n} {period}')
    text(590,48,'Most used languages',22,weight=700)
    langs = counts.most_common(3)
    total_bytes = sum(counts.values())
    if len(counts)>3:
        langs.append(('Other', total_bytes-sum(n for _,n in langs)))
    box.append('<clipPath id="bar"><rect x="590" y="73" width="338" height="13" rx="6"/></clipPath>')
    pos = 590
    for i,((name,n),color) in enumerate(zip(langs,['#5889ac','#d7a566','#7e9d93','#927ca4'])):
        width = 338*n/total_bytes
        x,y = 590+(i%2)*181,115+57*(i//2)
        box.append(f'<rect clip-path="url(#bar)" x="{pos:.3f}" y="73" width="{width:.3f}" height="13" fill="{color}"/><circle cx="{x+5}" cy="{y-5}" r="5" fill="{color}"/>')
        text(x+18,y,name,17)
        text(x+18,y+21,f'{100*n/total_bytes:.2f}%',16,muted)
        captions.append(f'{name} {100*n/total_bytes:.2f}%')
        pos += width
    save('studio-stats','GitHub stats — '+', '.join(captions))
    return outputs


if __name__ == '__main__':
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    data = profile(now.date())
    template = refresh(Path(".github/studio.svg").read_text())
    render(data, True, template, *scene(now))
    panels = render(data, False, template, *scene(now))
    readme = Path('README.md')
    banner = readme.read_text().split('</picture>')[0] + '</picture>'
    for name, alt in panels:
        banner += f'''

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">
  <img width="100%" src="assets/{name}.svg" alt="{escape(alt)}">
</picture>'''
    readme.write_text(banner+'\n')
