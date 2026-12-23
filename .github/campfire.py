"""Pixel streak sprites, sampled at 12 frames per second."""
import math
from bisect import bisect_right

PALETTES = [
    None,
    ('dc5e39', 'ff9758', 'ffdf8c'),
    ('ec8a2b', 'ffcc45', 'fff3bf'),
    ('357ae1', '56c8fe', 'ddffff'),
    ('8752e6', 'ca87fe', 'fff0ff'),
]


def frame(level, t):
    paths = []

    def dot(x, y, color, w=1, h=1):
        paths.append(f'<path fill="#{color}" d="M{x} {y}h{w}v{h}h-{w}z"/>')

    if not level:
        dot(0, 10, '655049', 11, 2)
        dot(1, 9, '905d4b', 9)
        for j in range(3):
            dot(1+j*3, 9, 'ffac57' if (t+j*6)%18 < 8 else 'cf6246', 2)
            q = (t+12*j)%36
            if q < 29:
                dot(2+j*3+round(math.sin(q/5)), 8-q//4, '8996a6' if q < 13 else '515d69')
        return ''.join(paths)

    phase = t*math.pi/6
    for layer, color in enumerate(PALETTES[level]):
        width = 5-layer
        segments = []
        for x in range(-width, width+1):
            base = 12-round(2.6*(abs(x)/width)**3)
            height = ((9+level-layer*3)*(1-abs(x)/width*.76)
                      + 1.2*math.sin(phase+x*.9+layer) + .9*math.sin(phase*2-x))
            if abs(x) == 4 and layer == 0:
                height += 2
            top = max(-2, base-round(height))
            for y in range(top, base+1):
                offset = round(math.sin(phase+y*.45)*max(0,5-y)/5)
                segments.append(f'M{5+x+offset} {y}h1v1h-1z')
        paths.append(f'<path fill="#{color}" d="{"".join(segments)}"/>')
    if level > 1:
        for j in range(level):
            q = (t+5*j)%18
            if q >= 15:
                continue
            x = (-2 if j%2 else 12)+round(math.sin(q/4+j))
            y = 7-q//2
            color = PALETTES[level][1]
            dot(x,y,color)
            if level == 4 and q in (6,7,8):
                dot(x-1,y,color,3)
                dot(x,y-1,color,1,3)
    return ''.join(paths)


def campfire(days, center):
    level = bisect_right([1, 7, 30, 100], days)
    count = 12 if level == 1 else 36
    strip = ''.join(f'<g transform="translate(4 {3+16*t})">{frame(level,t)}</g>\n'
                    for t in range(count))
    return f"""<style>
    @media (prefers-reduced-motion:no-preference) {{
        .fire {{ animation: flicker {count//12}s steps({count}) infinite }}
    }}
    @keyframes flicker {{ to {{ transform: translateY(-{count*16}px) }} }}
    </style>
    <svg x="{round(center)-28}" y="77" width="57" height="48" viewBox="0 0 19 16"
         overflow="hidden" shape-rendering="crispEdges"><g class="fire">{strip}</g></svg>"""
