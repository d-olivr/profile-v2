"""pixelkit: paleta, fonte pixel 5x5, bevel e janelas estilo win98. so biblioteca padrao."""
import unicodedata
from xml.sax.saxutils import escape

P = dict(bg='#0D1117', gray='#C7C7B9', hi='#F7F7EF', lt='#E0E0D3', sh='#8C8C7E', dk='#2E2E27',
         tb='#9CBC54', tb2='#A8C870', lime='#98B850', mint='#60B080',
         l1='#C9E09A', d1='#6F8F3A', d2='#3F5A22', ink='#1F2B10', paper='#FBFBF6')

DEFS = ('<defs><linearGradient id="tg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9CBC54"/>'
        '<stop offset=".55" stop-color="#A8C870"/><stop offset="1" stop-color="#C9E09A"/></linearGradient>'
        '<linearGradient id="lp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F5A22"/>'
        '<stop offset="1" stop-color="#6F8F3A"/></linearGradient></defs>')

BASECSS = ('text{font-family:Tahoma,Verdana,"Segoe UI",sans-serif;text-rendering:geometricPrecision;shape-rendering:geometricPrecision}'
           '.m{font-family:"Courier New",Courier,monospace}'
           '.pop{transform-box:fill-box;transform-origin:center}'
           '@media (prefers-reduced-motion:reduce){*{animation:none!important}.cv,.cu,.hd{display:none}}')

G = {
 'A': ".###./#...#/#####/#...#/#...#", 'B': "####./#...#/####./#...#/####.",
 'C': ".####/#..../#..../#..../.####", 'D': "####./#...#/#...#/#...#/####.",
 'E': "#####/#..../###../#..../#####", 'F': "#####/#..../###../#..../#....",
 'G': ".####/#..../#.###/#...#/.###.", 'H': "#...#/#...#/#####/#...#/#...#",
 'I': "#####/..#../..#../..#../#####", 'J': "..###/...#./...#./#..#./.##..",
 'K': "#...#/#..#./###../#..#./#...#", 'L': "#..../#..../#..../#..../#####",
 'M': "#...#/##.##/#.#.#/#...#/#...#", 'N': "#...#/##..#/#.#.#/#..##/#...#",
 'O': ".###./#...#/#...#/#...#/.###.", 'P': "####./#...#/####./#..../#....",
 'Q': ".###./#...#/#.#.#/#..#./.##.#", 'R': "####./#...#/####./#..#./#...#",
 'S': ".####/#..../.###./....#/####.", 'T': "#####/..#../..#../..#../..#..",
 'U': "#...#/#...#/#...#/#...#/.###.", 'V': "#...#/#...#/#...#/.#.#./..#..",
 'W': "#...#/#...#/#.#.#/##.##/#...#", 'X': "#...#/.#.#./..#../.#.#./#...#",
 'Y': "#...#/.#.#./..#../..#../..#..", 'Z': "#####/...#./..#../.#.../#####",
 '0': ".###./#..##/#.#.#/##..#/.###.", '1': "..#../.##../..#../..#../.###.",
 '2': ".###./....#/..##./.#.../#####", '3': "####./....#/.###./....#/####.",
 '4': "#..#./#..#./#####/...#./...#.", '5': "#####/#..../####./....#/####.",
 '6': ".###./#..../####./#...#/.###.", '7': "#####/....#/...#./..#../..#..",
 '8': ".###./#...#/.###./#...#/.###.", '9': ".###./#...#/.####/....#/.###.",
 '-': "...../...../.###./...../.....", '.': "...../...../...../...../..#..",
 '_': "...../...../...../...../#####", ':': "...../..#../...../..#../.....",
 '!': "..#../..#../..#../...../..#..", '/': "....#/...#./..#../.#.../#....",
 ' ': "...../...../...../...../.....",
}
ACC = {'\u0301': '...#.', '\u0302': '..#..', '\u0303': '.#.#.'}


def n(v):
    return '%g' % round(v, 2)


def R(x, y, w, h, f, extra=''):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s"%s/>' % (n(x), n(y), n(w), n(h), f, extra)


def _runs(row):
    out, c = [], 0
    while c < len(row):
        if row[c] == '#':
            e = c
            while e < len(row) and row[e] == '#':
                e += 1
            out.append((c, e - c))
            c = e
        else:
            c += 1
    return out


def pwidth(s, sc=2):
    return len(s) * 6 * sc - sc


def ptext(s, x, y, sc=2, fill=None):
    """texto em fonte pixel embutida (desenhado como <path>, igual em qualquer sistema)."""
    d = []
    cx = x
    for ch in s:
        dec = unicodedata.normalize('NFD', ch.upper())
        rows = G.get(dec[0], G[' ']).split('/')
        for r, row in enumerate(rows):
            for c, w in _runs(row):
                d.append('M%s %sh%sv%sh-%sz' % (n(cx + c * sc), n(y + r * sc), n(w * sc), n(sc), n(w * sc)))
        for m in dec[1:]:
            if m in ACC:
                for c, w in _runs(ACC[m].replace('.', '.')):
                    d.append('M%s %sh%sv%sh-%sz' % (n(cx + c * sc), n(y - sc), n(w * sc), n(sc), n(w * sc)))
            elif m == '\u0327':
                d.append('M%s %sh%sv%sh-%sz' % (n(cx + 2 * sc), n(y + 5 * sc), n(sc), n(sc), n(sc)))
        cx += 6 * sc
    return '<path d="%s" fill="%s"/>' % (' '.join(d), fill or P['ink'])


def pmap(rows, colors, x, y, s=1):
    paths = {}
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch in colors:
                e = c
                while e < len(row) and row[e] == ch:
                    e += 1
                paths.setdefault(ch, []).append('M%s %sh%sv%sh-%sz' % (
                    n(x + c * s), n(y + r * s), n((e - c) * s), n(s), n((e - c) * s)))
                c = e
            else:
                c += 1
    return ''.join('<path d="%s" fill="%s"/>' % (' '.join(v), colors[k]) for k, v in paths.items())


def T(x, y, s, size=12, fill=None, bold=False, anchor=None, cls=None, extra=''):
    a = ' text-anchor="%s"' % anchor if anchor else ''
    b = ' font-weight="700"' if bold else ''
    c = ' class="%s"' % cls if cls else ''
    return '<text x="%s" y="%s" font-size="%s" fill="%s"%s%s%s%s>%s</text>' % (
        n(x), n(y), size, fill or P['dk'], b, a, c, extra, escape(s))


def raised(x, y, w, h, fill=None, hi=None, lt=None, sh=None, dk=None):
    return (R(x, y, w, h, dk or P['dk']) + R(x, y, w - 1, h - 1, hi or P['hi']) +
            R(x + 1, y + 1, w - 2, h - 2, sh or P['sh']) + R(x + 1, y + 1, w - 3, h - 3, lt or P['lt']) +
            R(x + 2, y + 2, w - 4, h - 4, fill or P['gray']))


def sunk(x, y, w, h, fill=None):
    return (R(x, y, w, h, P['hi']) + R(x, y, w - 1, h - 1, P['sh']) + R(x + 1, y + 1, w - 2, h - 2, P['lt']) +
            R(x + 1, y + 1, w - 3, h - 3, P['dk']) + R(x + 2, y + 2, w - 4, h - 4, fill or P['paper']))


def panel(x, y, w, h, fill=None):
    return R(x, y, w, h, P['hi']) + R(x, y, w - 1, h - 1, P['sh']) + R(x + 1, y + 1, w - 2, h - 2, fill or P['gray'])


def etched(x, y, w, h):
    return ('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="%s"/>' % (n(x + .5), n(y + .5), n(w - 1), n(h - 1), P['sh']) +
            '<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="%s"/>' % (n(x + 1.5), n(y + 1.5), n(w - 1), n(h - 1), P['hi']))


def tile(x, y, sz, code, fill, sc=None):
    sc = sc or (2 if sz >= 26 else 1)
    s = raised(x, y, sz, sz, fill, P['hi'], P['l1'], P['d1'], P['d2'])
    w, h = pwidth(code, sc), 5 * sc
    return s + ptext(code, x + int((sz - w) / 2), y + int((sz - h) / 2), sc, P['ink'])


def window(x, y, w, h, title, menu=None, buttons=True):
    """retorna (svg, y_do_conteudo). conteudo comeca em x+4."""
    s = raised(x, y, w, h)
    s += '<rect x="%s" y="%s" width="%s" height="18" fill="url(#tg)"/>' % (n(x + 3), n(y + 3), n(w - 6))
    ix = x + 6
    s += R(ix, y + 6, 12, 12, P['dk']) + R(ix + 1, y + 7, 10, 10, P['hi']) + R(ix + 1, y + 7, 10, 3, P['d1'])
    s += ptext(title, x + 24, y + 8, 2, P['ink'])
    if buttons:
        cx = x + w - 22
        mx = cx - 18
        nx = mx - 16
        by = y + 5
        for px in (nx, mx, cx):
            s += raised(px, by, 16, 14)
        s += R(nx + 4, by + 9, 6, 2, P['dk'])
        s += R(mx + 3, by + 3, 9, 8, P['dk']) + R(mx + 4, by + 5, 7, 5, P['gray'])
        for i in range(7):
            s += R(cx + 4 + i, by + 3 + i, 2, 1, P['dk']) + R(cx + 10 - i, by + 3 + i, 2, 1, P['dk'])
    cy = y + 21
    if menu:
        mxp = x + 10
        for m in menu:
            s += T(mxp, cy + 13, m, 12)
            mxp += len(m) * 7.2 + 16
        cy += 18
    return s, cy


def kf(name, stops):
    return '@keyframes %s{%s}' % (name, ''.join('%s{%s}' % (p, c) for p, c in stops))


def dly(i, d, total):
    """delay negativo: faz o item i entrar na fase certa de um ciclo de `total` s, com passo `d` s."""
    v = 0 if i == 0 else i * d - total
    return 'animation-delay:%gs' % round(v, 3)


def doc(w, h, body, css, title, desc=''):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100%%" viewBox="0 0 %d %d" shape-rendering="crispEdges" '
            'role="img" aria-label="%s"><title>%s</title><desc>%s</desc>%s<style>%s%s</style>%s</svg>\n') % (
        w, h, escape(title), escape(title), escape(desc), DEFS, BASECSS, css, body)


HG = ["kkkkkkkkkkk", "kwwwwwwwwwk", ".kwwwwwwwk.", "..kwwwwwk..", "...kwwwk...", "....kwk....", ".....k.....",
      "....kwk....", "...kwwwk...", "..kwwwwwk..", ".kwwwwwwwk.", "kwwwwwwwwwk", "kkkkkkkkkkk"]


def hourglass(x, y, s, total, name):
    """ampulheta pixelada com areia caindo (4 quadros em loop). retorna (svg, css)."""
    out = pmap(HG, {'k': P['dk'], 'w': P['hi']}, x, y, s)
    top = {1: (1, 9), 2: (2, 7), 3: (3, 5), 4: (4, 3), 5: (5, 1)}
    bot = {7: (5, 1), 8: (4, 3), 9: (3, 5), 10: (2, 7), 11: (1, 9)}
    frames = [((2, 3, 4, 5), ()), ((3, 4, 5), (11,)), ((4, 5), (10, 11)), ((), (9, 10, 11))]
    for i, (t, b) in enumerate(frames):
        g = ''.join(R(x + top[r][0] * s, y + r * s, top[r][1] * s, s, P['lime']) for r in t)
        g += ''.join(R(x + bot[r][0] * s, y + r * s, bot[r][1] * s, s, P['lime']) for r in b)
        out += '<g class="%s" opacity="%d" style="%s">%s</g>' % (name, 1 if i == 0 else 0, dly(i, total / 4, total), g)
    css = kf(name, [("0%,24.9%", "opacity:1"), ("25%,100%", "opacity:0")]) + '.%s{animation:%s %gs linear infinite}' % (name, name, total)
    return out, css


CURSOR = ["k..........", "kk.........", "kwk........", "kwwk.......", "kwwwk......", "kwwwwk.....", "kwwwwwk....",
          "kwwwwwwk...", "kwwwwwwwk..", "kwwwwwwwwk.", "kwwwwwkkkkk", "kwwkwwk....", "kwk.kwwk...", "kk..kwwk...",
          "k....kwwk..", ".....kwwk..", "......kk..."]


def cursor_arrow(x=0, y=0, s=2):
    return pmap(CURSOR, {'k': '#000000', 'w': '#FFFFFF'}, x, y, s)


def tile_icon(x, y, sz, rows, fill, ink=None):
    """tile bevelado com icone 16x16 (escala 2) centralizado."""
    off = (sz - 32) // 2
    return (raised(x, y, sz, sz, fill, P['hi'], P['l1'], P['d1'], P['d2']) +
            pmap(rows, {'#': ink or P['ink']}, x + off, y + off, 2))
