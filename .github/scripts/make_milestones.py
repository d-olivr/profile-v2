#!/usr/bin/env python3
"""(dev) gera milestone_data.py: icones 32x32 em pixel art estilo win98 (3d, dithering, contorno, sombra pontilhada).
desenho vetorial com luz no canto superior esquerdo -> reducao para 32x32 -> paleta win98 + dithering de bayer.
precisa de cairosvg + pillow (so para gerar; o build normal nao precisa)."""
import io
import pathlib
import string
import cairosvg
from PIL import Image

OUTL, SHAD = '#1E2018', '#8C8C7E'
RAMPS = """
#F8F8EE #E8E8DC #C7C7B9 #A8A89A #8C8C7E #6E6E62 #4A4A42
#FFFFFF #E0E0E0 #C0C0C0 #9A9A9A #6E6E6E #404040 #101010
#5A0E0A #9E1F18 #D6403A #F07A6E #FFB5AA
#8A4A10 #C8721C #F0A030 #FFD070
#7A5C10 #B8901C #E8C438 #FFF08A #FFFFC8
#164A16 #2A7A2A #4FA64F #8FD07A #C8F0B0
#3F5A22 #6F8F3A #98B850 #C9E09A #E4F2C8
#0E5560 #1E8A9A #5CC8D6 #A8E8F0
#0E1E5A #1F3A8A #3A6FD8 #6FA0F0 #A7C8F5 #D6E6FA #161E54 #2A3A9A #4A62C8
#4A3010 #7A5020 #A8783A #D0A868
"""
PAL = [OUTL, SHAD] + [c for c in RAMPS.split() if c not in (OUTL, SHAD)]
CH = string.ascii_letters + string.digits
assert len(PAL) <= len(CH), len(PAL)
RGB = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in PAL]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
SPREAD = 34


def nearest(r, g, b):
    best, bi = 1e18, 0
    for i, (pr, pg, pb) in enumerate(RGB):
        d = 3 * (r - pr) ** 2 + 4 * (g - pg) ** 2 + 2 * (b - pb) ** 2
        if d < best:
            best, bi = d, i
    return bi


def layer(defs, body, shadow=False, ol=0):
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="256" height="256"><defs>%s</defs>%s</svg>' % (defs, body)
    im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=256, output_height=256))).convert('RGBA')
    sm = im.convert('RGBa').resize((32, 32), Image.BOX).convert('RGBA')
    mask, grid = set(), {}
    for y in range(32):
        for x in range(32):
            r, g, b, a = sm.getpixel((x, y))
            if a >= 128:
                mask.add((x, y))
                off = (BAYER[y % 4][x % 4] / 16.0 - 0.47) * SPREAD
                grid[(x, y)] = nearest(max(0, min(255, r + off)), max(0, min(255, g + off)), max(0, min(255, b + off)))
    for (x, y) in list(mask):
        if any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            grid[(x, y)] = ol
    if shadow:
        for (x, y) in mask:
            q = (x + 1, y + 1)
            if q not in mask and (x + y) % 2 == 0 and q[0] < 32 and q[1] < 32:
                grid[q] = 1
    return [''.join(CH[grid[(x, y)]] if (x, y) in grid else '.' for x in range(32)) for y in range(32)]


def lg(i, stops, x1=0, y1=0, x2=1, y2=0, user=False):
    s = ''.join('<stop offset="%s" stop-color="%s"/>' % st for st in stops)
    u = ' gradientUnits="userSpaceOnUse"' if user else ''
    return '<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s"%s>%s</linearGradient>' % (i, x1, y1, x2, y2, u, s)


def rg(i, stops, cx=.35, cy=.3, r=.8):
    s = ''.join('<stop offset="%s" stop-color="%s"/>' % st for st in stops)
    return '<radialGradient id="%s" cx="%s" cy="%s" r="%s">%s</radialGradient>' % (i, cx, cy, r, s)


# ------------------------------------------------------------------ livros
def book(x, h, k):
    y = 26 - h
    w = 7
    top = '<polygon points="%s,%s %s,%s %s,%s %s,%s" fill="url(#%st)"/>' % (x, y, x + 2, y - 2, x + w + 2, y - 2, x + w, y, k)
    side = '<polygon points="%s,%s %s,%s %s,%s %s,%s" fill="url(#%ss)"/>' % (x + w, y, x + w + 2, y - 2, x + w + 2, y + h - 2, x + w, y + h, k)
    spine = '<rect x="%s" y="%s" width="%s" height="%s" fill="url(#%sg)"/>' % (x, y, w, h, k)
    band = ''.join('<rect x="%s" y="%s" width="%s" height="1.4" fill="#F2D45C"/><rect x="%s" y="%s" width="%s" height=".5" fill="#FFF08A"/>' %
                   (x, by, w, x, by, w) for by in (y + 2.6, y + h - 4.4))
    label = '<rect x="%s" y="%s" width="%s" height="5" fill="#FFF6D8"/><rect x="%s" y="%s" width="%s" height=".6" fill="#B8901C"/>' % (
        x + 1.3, y + 6.4, w - 2.6, x + 1.3, y + 10.8, w - 2.6)
    return top + spine + side + band + label


BOOKDEF = ''.join(
    lg(k + 'g', [(0, a), (.45, b), (1, c)]) + lg(k + 't', [(0, d), (1, e)], 0, 0, 1, 1) + lg(k + 's', [(0, c), (1, f)])
    for k, a, b, c, d, e, f in (('r', '#F59A8E', '#D6403A', '#8E1F1B', '#FFD2CB', '#F07A6E', '#5A0E0A'),
                                ('b', '#B7D3FA', '#3A6FD8', '#1F3A8A', '#E0EEFF', '#8FB8F0', '#0E1E5A'),
                                ('g', '#C8F0B0', '#4FA64F', '#1E5A1E', '#E4FAD8', '#9AD68A', '#0E3A0E'))
) + lg('sh', [(0, '#E0B070'), (.4, '#A8783A'), (1, '#6A4418')], 0, 0, 0, 1)
SHELF = '<rect x="1" y="26" width="30" height="4.5" fill="url(#sh)"/><rect x="1" y="26" width="30" height=".8" fill="#F0D090"/>'


def books():
    return BOOKDEF, [(SHELF + book(3, 18, 'r') + book(21, 15, 'g'), None, 1, True), (book(12, 22, 'b'), 'mb', 1, False)]


# ------------------------------------------------------------------ bequer
def beaker():
    d = (lg('gl', [(0, '#FFFFFF'), (.5, '#DCEFF8'), (1, '#9DBFD0')]) + lg('lq', [(0, '#C9E09A'), (.4, '#98B850'), (1, '#3F5A22')], 0, 0, 1, 1) +
         lg('rim', [(0, '#FFFFFF'), (1, '#8C9CA8')]))
    flask = '<polygon points="12,3 20,3 20,12 27,25 26,28.5 6,28.5 5,25 12,12" fill="url(#gl)"/>'
    liquid = ('<polygon points="9.3,17 22.7,17 27,25 26,28.5 6,28.5 5,25" fill="url(#lq)"/>'
              '<ellipse cx="16" cy="17" rx="6.7" ry="1.7" fill="#E4F2C8"/><ellipse cx="14.5" cy="16.8" rx="3.2" ry=".8" fill="#FFFFFF" opacity=".7"/>')
    shine = ('<polygon points="13,4 14.4,4 14.4,12 8,24.5 6.8,24.5 13,12" fill="#FFFFFF" opacity=".75"/>'
             '<rect x="11" y="2" width="10" height="2.2" rx="1" fill="url(#rim)"/>')
    return d, [(flask + liquid + shine, None, 1, True),
               ('<circle cx="12" cy="24" r="1.7" fill="#E4F2C8"/><circle cx="11.6" cy="23.6" r=".6" fill="#FFFFFF"/>', 'mbub1', 1, False),
               ('<circle cx="19.5" cy="22" r="1.3" fill="#E4F2C8"/><circle cx="19.2" cy="21.7" r=".5" fill="#FFFFFF"/>', 'mbub2', 1, False)]


# ------------------------------------------------------------------ certificado
def cert():
    d = (lg('pp', [(0, '#FFFFFF'), (1, '#E0E0D0')], 0, 0, 1, 1) + rg('gd', [(0, '#FFF6B0'), (.45, '#F2D45C'), (1, '#9A6E08')]) +
         lg('rb', [(0, '#F07A6E'), (1, '#8E1F1B')]) + lg('bb', [(0, '#6FA0F0'), (1, '#1F3A8A')]))
    paper = ('<polygon points="26,9 28,11 28,29 26,27" fill="#8C8C7E"/><polygon points="6,27 8,29 28,29 26,27" fill="#6E6E62"/>'
             '<polygon points="5,3 19,3 24,8 24,27 5,27" fill="url(#pp)"/><polygon points="19,3 19,8 24,8" fill="#C7C7B9"/>'
             '<rect x="8" y="7" width="8" height="2.6" fill="#3A6FD8"/><rect x="8" y="7" width="8" height=".8" fill="#A7C8F5"/>'
             '<rect x="8" y="12" width="13" height="1.4" fill="#8C8C7E"/><rect x="8" y="15.2" width="13" height="1.4" fill="#8C8C7E"/>'
             '<rect x="8" y="18.4" width="6" height="1.4" fill="#8C8C7E"/>')
    seal = ('<polygon points="16,24 19.5,24 19,31.5 17.5,29.6 16,31.5" fill="url(#rb)"/><polygon points="20.5,24 24,24 24.5,31.5 22.8,29.6 21.2,31.5" fill="url(#bb)"/>'
            '<circle cx="20" cy="21" r="5.4" fill="url(#gd)"/><circle cx="20" cy="21" r="3.4" fill="none" stroke="#B8860B" stroke-width=".9"/>')
    star = '<polygon points="17.6,16.2 18.3,18.5 20.6,19.2 18.3,19.9 17.6,22.2 16.9,19.9 14.6,19.2 16.9,18.5" fill="#FFFFFF"/>'
    return d, [(paper + seal, None, 1, True), (star, 'msp', 0, False)]


# ------------------------------------------------------------------ monitor
def monitor():
    d = (lg('bd', [(0, '#F8F8EE'), (.5, '#C7C7B9'), (1, '#8C8C7E')], 0, 0, 1, 1) + rg('sc', [(0, '#6FA0F0'), (.6, '#1F3A8A'), (1, '#0E1E5A')], .4, .35, .85) +
         lg('nk', [(0, '#C7C7B9'), (1, '#6E6E62')], 0, 0, 0, 1) + lg('bs', [(0, '#E8E8DC'), (1, '#8C8C7E')], 0, 0, 0, 1))
    body = ('<rect x="3" y="2" width="26" height="21" rx="1.5" fill="url(#bd)"/><rect x="27" y="3" width="2" height="19" fill="#8C8C7E" opacity=".7"/>'
            '<rect x="4" y="2.4" width="22" height=".9" fill="#FFFFFF"/><rect x="6" y="5" width="20" height="15" rx="1" fill="#4A4A42"/>'
            '<rect x="7.2" y="6.2" width="17.6" height="12.6" rx=".8" fill="url(#sc)"/>'
            '<polygon points="8,7 15,7 8,14" fill="#FFFFFF" opacity=".33"/><rect x="8" y="17.6" width="16" height=".6" fill="#A7C8F5"/>'
            '<rect x="8" y="21" width="6" height=".9" fill="#6E6E62"/><circle cx="24" cy="21.2" r=".9" fill="#7CFC00"/>'
            '<polygon points="11,23 21,23 23,25.5 9,25.5" fill="url(#nk)"/><rect x="6" y="25.5" width="20" height="3.2" rx="1" fill="url(#bs)"/>')

    def bars(hs):
        out = ''
        for x, h, c, hi in ((9, hs[0], '#98B850', '#C9E09A'), (14, hs[1], '#F2D45C', '#FFF08A'), (19, hs[2], '#5CC8D6', '#A8E8F0')):
            out += '<rect x="%s" y="%s" width="3.6" height="%s" fill="%s"/><rect x="%s" y="%s" width="3.6" height=".9" fill="%s"/>' % (x, 17.6 - h, h, c, x, 17.6 - h, hi)
        return out
    return d, [(body, None, 1, True), (bars((4, 8, 6)), 'mfa', 1, False), (bars((9, 5, 10)), 'mfb', 0, False)]


# ------------------------------------------------------------------ nuvem
def cloud():
    d = (lg('cl', [(0, '#FFFFFF'), (.5, '#CFE3FA'), (1, '#6F9BDD')], 5, 6, 27, 27, True) + lg('ar', [(0, '#FFD070'), (1, '#C8721C')], 0, 0, 0, 1))
    shapes = ''.join(s % 'url(#cl)' for s in ('<circle cx="10" cy="19" r="6.2" fill="%s"/>', '<circle cx="16.5" cy="13.5" r="8.2" fill="%s"/>',
                                              '<circle cx="23.5" cy="18.5" r="6.2" fill="%s"/>', '<rect x="10" y="19" width="13.5" height="6.4" fill="%s"/>'))
    shine = '<ellipse cx="13" cy="10.5" rx="5" ry="2.3" transform="rotate(-25 13 10.5)" fill="#FFFFFF" opacity=".85"/>'
    arrow = '<path d="M5 28.2 Q15 31.8 25 27" stroke="url(#ar)" stroke-width="2.2" fill="none" stroke-linecap="round"/><polygon points="24,24.2 29.2,26.6 25,30" fill="#E8892B"/>'
    return d, [(arrow, None, 1, False), (shapes + shine, 'mbob', 1, False)]


# ------------------------------------------------------------------ capelo
def cap():
    d = (lg('tp', [(0, '#6A82E0'), (.5, '#2A3A9A'), (1, '#1A2466')], 2, 4, 30, 19, True) + lg('lf', [(0, '#34469E'), (1, '#22308A')], 0, 0, 0, 1) +
         lg('cb', [(0, '#4A62C8'), (.5, '#2A3A9A'), (1, '#161E54')]) + rg('gl', [(0, '#FFF6B0'), (.5, '#F2D45C'), (1, '#9A6E08')]) +
         lg('tl', [(0, '#FFF08A'), (.5, '#E8C438'), (1, '#9A6E08')]))
    body = ('<path d="M8.5 15.5 L8.5 23 Q16 28.5 23.5 23 L23.5 15.5 Z" fill="url(#cb)"/>'
            '<polygon points="2,11.5 16,19 16,22.2 2,14.7" fill="url(#lf)"/><polygon points="16,19 30,11.5 30,14.7 16,22.2" fill="#1A2466"/>'
            '<polygon points="16,4 30,11.5 16,19 2,11.5" fill="url(#tp)"/>'
            '<path d="M16 11.5 L27.5 13.4" stroke="#E8C438" stroke-width="1.2" fill="none"/><circle cx="16" cy="11.5" r="1.6" fill="url(#gl)"/>')
    ta = ('<rect x="27" y="13.2" width="1.3" height="7.4" fill="#E8C438"/><polygon points="26,20.4 29.3,20.4 30,27.4 25.3,27.4" fill="url(#tl)"/>'
          '<rect x="26" y="22.5" width="3.4" height=".6" fill="#9A6E08"/>')
    tb = ('<polygon points="27,13.2 28.3,13.2 27.2,20.6 25.9,20.6" fill="#E8C438"/><polygon points="24.8,20.4 28.1,20.4 29,27.4 24.2,27.2" fill="url(#tl)"/>'
          '<rect x="25" y="22.5" width="3.4" height=".6" fill="#9A6E08"/>')
    return d, [(body, None, 1, True), (ta, 'mta', 1, False), (tb, 'mtb', 0, False)]


if __name__ == '__main__':
    out = []
    for fn in (books, beaker, cert, monitor, cloud, cap):
        defs, layers = fn()
        out.append([(cls, op, layer(defs, body, sh)) for body, cls, op, sh in layers])
    with open(pathlib.Path(__file__).with_name('milestone_data.py'), 'w') as f:
        f.write('"""gerado por make_milestones.py: icones 32x32 (paleta + camadas)."""\nPAL = %r\nCH = %r\nICONS = [\n' % (PAL, CH[:len(PAL)]))
        for ic in out:
            f.write('    [\n')
            for cls, op, rows in ic:
                f.write('        (%r, %r, [\n%s        ]),\n' % (cls, op, ''.join('            %r,\n' % r for r in rows)))
            f.write('    ],\n')
        f.write(']\n')
    print('ok', len(PAL), 'cores')
