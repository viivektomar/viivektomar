"""Generate the profile panels from public GitHub data."""
import json
import subprocess
from collections import Counter
from datetime import date, datetime, timedelta, timezone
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


def profile():
    user = query('createdAt followers{totalCount} repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}')
    start = date.fromisoformat(user["createdAt"][:10])
    today = datetime.now(timezone.utc).date()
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


def render(data, dark):
    followers, repos, stars, start, total, current, best, counts = data
    bg, border, fg, muted, green, chip = (
        ("#161b22","#30363d","#f0f6fc","#a6b0bc","#3fb950","#212830") if dark else
        ("#f6f8fa","#d1d9e0","#1f2328","#59636e","#1a7f37","#ffffff"))
    outputs = []
    def title(label, height):
        return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" width="960" height="{height}" font-family="Arial, sans-serif">',
                f'<rect x="1" y="1" width="958" height="{height-2}" rx="14" fill="{bg}" stroke="{border}"/>',
                pixels(32, 28, '> '+label, 2.3, green)]

    def text(x, y, value, size=18, color=fg, weight=400, anchor='start'):
        box.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>')

    def save(name, alt):
        filename = name + ('-dark' if dark else '') + '.svg'
        Path('assets', filename).write_text('\n'.join(box + ['</svg>\n']))
        outputs.append((name,alt))

    box = title("ABOUT ME", 219)
    text(32, 92, 'Vivek Tomar', 34, weight=700)
    bio = 'Python developer building Ragline, a tool for searching documents'
    detail = 'and tracing answers back to the original page.'
    text(32, 128, bio, 21)
    text(32, 155, detail, 21)
    meta = f'{followers} followers   ·   {repos} public repositories   ·   ★ {stars} star' + ('s' if stars != 1 else '')
    text(32, 192, meta, 17, muted)
    box.append(f'<path fill="none" stroke="{fg}" stroke-width="3" d="M786 38h142v142H786z"/><path fill="#efefef" d="M793 45h128v128H793z"/>')
    box.append('<path fill="#a747d5" fill-rule="evenodd" d="M825 60h64v40h16v58h-20v-39h-56v39h-20v-58h16z M847 78v22h20V78z"/>')
    save('about',f'About Vivek Tomar. {bio} {detail} {meta}')

    box = title("TECH STACK", 132)
    tools = ['Python','LangGraph','LangChain','Qdrant','SQLite','Flask']
    x = 32
    for name, width in zip(tools,[126,170,165,135,125,110]):
        box.append(f'<rect x="{x}" y="64" width="{width}" height="43" rx="7" fill="{chip}" stroke="{border}"/>')
        text(x+width/2,92,name,20,weight=600,anchor='middle')
        x += width+13
    save('stack','Tech stack — '+', '.join(tools))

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
        color = green if x == 279 else fg
        scale = min(5,142/(len(str(n))*6))
        box.append(pixels(x-(len(str(n))*6-1)*scale/2,90,str(n),scale,color))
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
    for i,((name,n),color) in enumerate(zip(langs,['#4085cf','#ef9139','#87929f','#a879df'])):
        width = 338*n/total_bytes
        x,y = 590+(i%2)*181,115+57*(i//2)
        box.append(f'<rect clip-path="url(#bar)" x="{pos:.3f}" y="73" width="{width:.3f}" height="13" fill="{color}"/><circle cx="{x+5}" cy="{y-5}" r="5" fill="{color}"/>')
        text(x+18,y,name,17)
        text(x+18,y+21,f'{100*n/total_bytes:.2f}%',16,muted)
        captions.append(f'{name} {100*n/total_bytes:.2f}%')
        pos += width
    save('stats','GitHub stats — '+', '.join(captions))
    return outputs


if __name__ == '__main__':
    data = profile()
    render(data, True)
    panels = render(data, False)
    readme = Path('README.md')
    banner = readme.read_text().split('</picture>')[0] + '</picture>'
    for name, alt in panels:
        banner += f'''

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">
  <img width="100%" src="assets/{name}.svg" alt="{escape(alt)}">
</picture>'''
    readme.write_text(banner+'\n')
