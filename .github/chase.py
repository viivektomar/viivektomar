"""Draw a looping rooftop chase using the studio palette."""
from random import Random


def chase(dark):
    sky, back, front, star, roof = (
        ('#0d1117','#182638','#253b50','#ffe6b6','#49617a') if dark else
        ('#ffffff','#e0ebef','#aec7d2','#47759a','#527889'))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="108" viewBox="0 0 320 36" shape-rendering="crispEdges">',
           """<style>
@media (prefers-reduced-motion:no-preference){
.run{animation:run 10s steps(110) infinite}
.turn{animation:turn 10s steps(1) infinite}
.ball{animation:ball 10s steps(110) infinite}
.hop{animation:hop 10s linear infinite}
.roll{animation:roll .65s steps(8) infinite}
.jump{animation:jump .5s steps(3) infinite}
.paws{animation:paws .5s steps(1) infinite}
.spark{animation:spark 2s steps(2) infinite alternate}
.run,.turn,.ball,.hop{animation-delay:-2.5s}
}
@keyframes run{0%,100%{transform:translateX(-110px)}50%{transform:translateX(110px)}}
@keyframes turn{0%,100%{transform:scaleX(1)}50%{transform:scaleX(-1)}}
@keyframes ball{0%,100%{transform:translateX(-135px)}6%{transform:translateX(-64px)}44%{transform:translateX(135px)}50%{transform:translateX(135px)}56%{transform:translateX(64px)}94%{transform:translateX(-135px)}}
@keyframes hop{0%,6%,50%,56%,100%{transform:translateY(0)}2%,54%{transform:translateY(-18px)}3%,53%{transform:translateY(-21px)}4%,52%{transform:translateY(-18px)}}
@keyframes roll{to{transform:rotate(360deg)}}
@keyframes jump{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}
@keyframes paws{50%{transform:translateX(2px)}}
@keyframes spark{to{opacity:.25}}
</style>"""]
    def rect(x,y,w,h,c):
        out.append(f'<path fill="{c}" d="M{x} {y}h{w}v{h}h-{w}z"/>')
    rng = Random(34)
    for layer,c in enumerate((back,front)):
        x = 0
        while x < 320:
            w = rng.randint(7,18)
            y = rng.randint(10,23)+layer*6
            rect(x,y,w,32-y,c)
            if rng.random()<.5:
                rect(x+2,y-2,4,2,c)
                rect(x+3,y-5,1,3,c)
            for i in range(x+2,x+w-1,3):
                for j in range(y+2,30,4):
                    if rng.random()<.26:
                        rect(i,j,1,2,back if layer else sky)
            x+=w
    out.append('<g class="spark">')
    for x,y in [(15,5),(57,9),(89,4),(151,7),(195,4),(252,8),(300,6)]:
        rect(x-1,y,3,1,star)
        rect(x,y-1,1,3,star)
    out.append('</g>')
    rect(0,32,320,1,roof)
    rect(0,33,320,3,front)
    for x in range(1,320,13):
        rect(x,33,1,3,back)
    out.append('<g transform="translate(160 32)"><g class="run"><g class="turn"><g class="jump">')
    palette = dict(o='#d7a566',b='#a2704a',w='#fff1cf',k='#182636')
    def sprite(rows,x,y):
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch!='.':
                    rect(x+i,y+j,1,1,palette[ch])
    sprite(['.............o......o','.............oo....oo','oo...........oooooooo',
            '.oo.........oobooboooo','..oooo......oooooooooo','.....oobooobooookoooko',
            '.....obbooobooowwwwwww','....oooooooooooowwkww.','....ooooooooooooooww..',
            '.....oowwwwwwwwwo.....'],-11,-12)
    out.append('<g class="paws">')
    sprite(['.oo..oo....oo..oo','ww...ww....ww...ww'],-9,-2)
    out.append('</g></g></g></g><g transform="translate(0 -4)"><g class="ball" transform="translate(26 0)"><g class="hop"><g class="roll">')
    palette.update(o='#d16d56', w='#ffe2a8')
    sprite(['..oooo..','.oowwwo.','oowooowo','owooowoo','oowowooo','ooowooow','.owooow.','..oooo..'],-4,-4)
    out.append('</g></g></g></g></g></svg>')
    return '\n'.join(out)
