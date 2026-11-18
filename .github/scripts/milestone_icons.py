"""icones dos marcos (32x32, pixel art estilo win98) + micro-animacoes em css. dados em milestone_data.py."""
from pixelkit import kf
from milestone_data import PAL, CH, ICONS as DATA

CMAP = dict(zip(CH, PAL))


def gray(h):
    if h in ('#1E2018',):
        return '#5E5E55'
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    v = int(140 + (0.3 * r + 0.59 * g + 0.11 * b) * 0.35)
    return '#%02X%02X%02X' % (v, v, v)


def layer_svg(rows, ox, oy, sc, grayed=False):
    runs = {}
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c = row[x]
            if c == '.':
                x += 1
                continue
            e = x
            while e < len(row) and row[e] == c:
                e += 1
            runs.setdefault(c, []).append('M%d %dh%dv%dh-%dz' % (ox + x * sc, oy + y * sc, (e - x) * sc, sc, (e - x) * sc))
            x = e
    return ''.join('<path d="%s" fill="%s"/>' % (' '.join(v), gray(CMAP[c]) if grayed else CMAP[c]) for c, v in runs.items())


CSS = (kf('mb', [("0%,64%", "transform:translateY(0)"), ("72%,88%", "transform:translateY(-6px)"), ("96%,100%", "transform:translateY(0)")]) +
       '.mb{animation:mb 4s ease-in-out infinite}' +
       kf('mbub', [("0%", "transform:translateY(0);opacity:0"), ("15%", "opacity:1"), ("85%", "transform:translateY(-12px);opacity:1"),
                   ("100%", "transform:translateY(-12px);opacity:0")]) +
       '.mbub1{animation:mbub 3s linear infinite}.mbub2{animation:mbub 3s linear -1.5s infinite}' +
       kf('msp', [("0%,55%", "opacity:0"), ("60%,80%", "opacity:1"), ("85%,100%", "opacity:0")]) + '.msp{animation:msp 2.4s linear infinite}' +
       kf('mfa', [("0%,49%", "opacity:1"), ("50%,100%", "opacity:0")]) + '.mfa{animation:mfa 2s linear infinite}' +
       kf('mfb', [("0%,49%", "opacity:0"), ("50%,100%", "opacity:1")]) + '.mfb{animation:mfb 2s linear infinite}' +
       kf('mbob', [("0%,49%", "transform:translateY(0)"), ("50%,100%", "transform:translateY(-2px)")]) + '.mbob{animation:mbob 1.6s linear infinite}' +
       '.mta{animation:mfa 1.2s linear infinite}.mtb{animation:mfb 1.2s linear infinite}')


def icon(i, ox, oy, sc=2, animate=True, grayed=False):
    out = ''
    for cls, op, rows in DATA[i]:
        body = layer_svg(rows, ox, oy, sc, grayed)
        if cls and animate:
            out += '<g class="%s" opacity="%s">%s</g>' % (cls, op, body)
        elif cls:
            out += body if op else ''
        else:
            out += body
    return out
