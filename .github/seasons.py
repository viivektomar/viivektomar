"""Render the studio and rooftop together from one Kolkata timestamp."""
import re
from random import Random
from chase import chase

def scene(now):
    season = 0 if now.month in (12, 1, 2) else 1 if now.month <= 5 else 2 if now.month <= 9 else 3
    period = 0 if 6 <= now.hour < 10 else 1 if 10 <= now.hour < 17 else 2 if 17 <= now.hour < 19 else 3
    return (season, period)
TOYS = ('a snowball', 'a ball of yarn', 'a yellow ball through puddles', 'a windblown leaf')

def box(x, y, w, h, c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{c}"/>'

def motion(content, dx, dy, d, p):
    return f'<g style="animation:drift {d}s steps({max(abs(dx), dy)}) {-round(p * d, 2)}s infinite;--x:{dx}px;--y:{dy}px">{content}</g>'
style = '<style>@keyframes drift{to{transform:translate(var(--x),var(--y))}}@media(prefers-reduced-motion:reduce){g{animation:none!important}}</style>'

def make(template, s, t, dark):
    (header, stars, disc, clouds, buildings, desk) = template.split('<!-- layer -->\n')
    b = chase(True)
    if not dark:
        header = header.replace('#f0f6fc', '#1f2328').replace('#9198a1', '#59636e').replace('#83c5ae', '#538476')
        b = b.replace('#0d1117', '#ffffff').replace('#ffe6b6', '#47759a')
    r = Random(430)
    (winter, summer, rain, fall) = [s == i for i in range(4)]
    night = t == 3
    (sky, mid, base, sun, cloud, far, near, front) = ['819fc5 ffd6aa fff1cc fff4ce ffead1 978caa 666b89 394762', '4c99cc 98d9ef f9edc3 fff5b8 e3f5f6 77a4bb 547e99 335974', '6c6295 f08c70 ffc579 ffd787 f3ae83 955e72 614761 352e49', '101c34 243e5a 657998 fff8df 425974 425875 30455e 22374a'][t].split()
    if rain:
        (sky, mid, base, cloud, far, near, front) = ['576c85 97b1b6 d6c7b9 758b9c 627c89 3e5769 253c50', '405e76 8ba9b4 d4dee0 628193 537488 365568 223b50', '3a405f 8b7582 c99f94 605971 605970 40455e 272943', '10192c 2a4256 526a7b 354c61 334e60 243949 162737'][t].split()
    if winter and t < 2:
        (mid, base, far, near, front) = 'c2deeb f2f5fc 8ea9c2 627f9b 3f526e'.split()
    if fall and t < 2:
        (mid, base, far, near, front) = 'f7b572 fadde0 bc7864 895767 573e55'.split()

    def weather(w, h):
        out = ''
        if summer:
            if night:
                for i in range(w // 14):
                    out += f'<g class="spark" style="animation-delay:-{round(r.random() * 2, 2)}s">' + box(r.randrange(w), r.randrange(h), 1, 1, 'ffda88') + '</g>'
            else:
                for (x, y) in [(8, 10), (16, 6), (24, 9)]:
                    out += motion(box(x, y, 2, 1, '31425b') + box(x + 2, y + 1, 1, 1, '31425b') + box(x + 3, y, 2, 1, '31425b'), w, 0, 20, 0.27)
            return out
        for i in range(int(w * h / (75 if rain else 135 if winter else 930))):
            x = r.randrange(-15, w + 18)
            if fall:
                c = r.choice(['f8b751', 'd86439', 'ffce76'])
                part = box(x, 0, 3, 2, c) + box(x + 2, -1, 2, 1, c) + box(x - 1, 2, 1, 1, 'a55532')
            elif rain:
                part = box(x, 0, 0.6, 3, 'b1d9f2') + box(x - 1, 3, 0.6, 2, 'b1d9f2')
            else:
                part = box(x, 0, 1 + i % 2, 1 + i % 2, 'f5fbff')
            out += f'<g opacity="{r.choice([0.45, 0.75, 0.95])}">' + motion(part, -h // 4 if rain else h if fall else r.randrange(-13, 13), h + 3, round(h * r.uniform(0.009, 0.014) if rain else h * r.uniform(0.064, 0.135), 2), r.random()) + '</g>'
        return out

    def cap(m):
        (x, y, w) = map(int, m.groups())
        return m[0] + (box(x, y, w, 1, 'd6efff') if w >= 6 else '')
    window = header
    for (old, new) in zip(['101c34', '243e5a', '657998'], [sky, mid, base]):
        window = window.replace(old, new)
    window += style + '<clipPath id="pane"><rect x="234" y="8" width="145" height="80"/></clipPath><g clip-path="url(#pane)">'
    if night and (not rain):
        window += stars
    window += f'<g transform="translate({[-32, 0, -69, 0][t]} {[9, -6, 12, 0][t]})" opacity="{(0.38 if rain else 1)}">' + disc.replace('fff8df', sun) + '</g>'
    window += clouds.replace('425974', cloud).replace('516c85', cloud)
    city = buildings
    for (old, new) in zip(['425875', '30455e', '22374a'], [far, near, front]):
        city = city.replace(old, new)
    if t < 2 and (not rain):
        city = city.replace('f3e6be', near).replace('f0d5a4', far)
    if winter:
        city = re.sub('<path fill="#\\w+" d="M(\\d+) (\\d+)h(\\d+)v[^>]+/>', cap, city)
    window += city + '<g transform="translate(234 8)">' + weather(145, 80) + '</g></g>' + desk
    if winter:
        window = window.replace('#73949a', '#deefff')
    if t < 2:
        window = window.replace('98765d', 'c69468')
    strip = b.replace('#182638', '#' + near).replace('#253b50', '#' + front).replace('#49617a', '#' + far)
    strip = strip.replace('<style>', style + '<style>', 1)
    if not night or rain:
        strip = re.sub('<g class="spark">.*?</g>', '', strip, flags=re.S)
    extra = ''
    if winter:
        strip = strip.replace('d16d56', 'e2f4ff').replace('ffe2a8', 'a2c9e1')
        extra = box(0, 32, 320, 2, 'e6f6ff') + box(0, 34, 320, 1, '8bb1cb')
        for i in range(38):
            extra += box(r.randrange(318), 31, r.randrange(2, 8), 1, 'e6f6ff')
        strip = strip.replace('<g class="paws">', box(0, -6, 3, 2, 'ce5140') + box(-4, -6, 5, 1, 'f58954') + '<g class="paws">')
    if rain:
        strip = strip.replace('d16d56', 'ffb435')
        for x in [7, 54, 87, 140, 181, 234, 280]:
            extra += box(x, 32, 24, 2, '6295ab') + box(x + 5, 34, 12, 1, '456785') + '<g class="spark">' + box(x + 3, 32, 7, 1, 'c4e9ef') + box(x + 15, 33, 5, 1, '9ad1e1') + '</g>'
    if fall:
        for i in range(53):
            extra += box(r.randrange(319), r.randrange(31, 35), r.randrange(1, 4), 1, r.choice(['e58c49', 'ad5034', 'ffc466']))
        strip = re.sub('(<g class="roll">).*?(?=</g>)', lambda m: m[1] + box(-3, -2, 6, 5, 'e87736') + box(-1, -4, 2, 8, 'ffa240') + box(-4, -3, 2, 3, 'ffbf52') + box(2, -3, 2, 3, 'ffbf52') + box(0, 2, 1, 3, 'bd6336'), strip, flags=re.S)
    strip = strip.replace('<g transform="translate(160 32)">', extra + weather(320, 32) + '<g transform="translate(160 32)">')
    return (window, strip)
