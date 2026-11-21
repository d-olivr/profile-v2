"""sprites cozy em pixel art (mesinha com abajur, canequinha, plantinhas) + micro-animacoes. so biblioteca padrao."""
from pixelkit import kf

OL = '#3A2418'
WD, WM, WL = '#6B4226', '#8A5A38', '#B07A4C'
TC, TD = '#C8754A', '#9A5232'
LF, LD, LL = '#6FA05A', '#4A7A3E', '#9CC77A'
YL, YD, YH = '#F2C14E', '#C8922A', '#FFE08A'
CR = '#F3E3BC'


class Cv:
    def __init__(self):
        self.g = {}

    def p(self, x, y, c):
        self.g[(x, y)] = c

    def r(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.g[(x, y)] = c

    def o(self, x0, y0, x1, y1, fill, line=OL):
        self.r(x0, y0, x1, y1, line)
        self.r(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)

    def e(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.g[(x, y)] = c

    def svg(self, ox, oy, sc):
        runs = {}
        ys = sorted({y for _, y in self.g})
        for y in ys:
            xs = sorted(x for x, yy in self.g if yy == y)
            i = 0
            while i < len(xs):
                c = self.g[(xs[i], y)]
                j = i
                while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1 and self.g[(xs[j + 1], y)] == c:
                    j += 1
                runs.setdefault(c, []).append('M%d %dh%dv%dh-%dz' % (ox + xs[i] * sc, oy + y * sc, (xs[j] - xs[i] + 1) * sc, sc, (xs[j] - xs[i] + 1) * sc))
                i = j + 1
        return ''.join('<path d="%s" fill="%s"/>' % (' '.join(v), c) for c, v in runs.items())


def _plant(c, x, y, big=True):
    """vasinho de terracota com folhas, canto superior esquerdo em (x, y)."""
    c.o(x + 1, y + 8, x + 8, y + 13, TC)
    c.r(x, y + 7, x + 9, y + 8, OL); c.r(x + 1, y + 7, x + 8, y + 7, TD)
    c.r(x + 2, y + 9, x + 3, y + 12, '#E0936A')
    c.r(x + 4, y + 4, x + 5, y + 7, LD)
    for (cx, cy, rx, ry) in ((x + 2.5, y + 3.5, 2.4, 3), (x + 7, y + 3.5, 2.4, 3), (x + 4.8, y + 1.8, 2.4, 3)):
        c.e(cx, cy, rx, ry, LF)
    for (px, py) in ((x + 2, y + 2), (x + 7, y + 2), (x + 4, y + 0)):
        c.p(px, py, LL)


def _mug(c, x, y):
    c.o(x, y, x + 5, y + 5, '#E8A0A0')
    c.p(x + 6, y + 2, OL); c.p(x + 6, y + 3, OL); c.p(x + 7, y + 2, OL); c.p(x + 7, y + 3, OL)
    c.r(x + 1, y + 1, x + 4, y + 1, '#8A4A3A'); c.p(x + 1, y + 2, '#F6C6C6')


CSS = (kf('glow', [("0%,100%", "opacity:.16"), ("50%", "opacity:.36")]) + '.glow{animation:glow 3.2s ease-in-out infinite}' +
       kf('steam', [("0%", "transform:translateY(0);opacity:0"), ("25%", "opacity:.9"), ("100%", "transform:translateY(-9px);opacity:0")]) +
       '.st1{animation:steam 2.6s linear infinite}.st2{animation:steam 2.6s linear -1.3s infinite}')


def _steam(x, y, sc, ox, oy):
    a, b = Cv(), Cv()
    a.r(x, y, x, y + 1, '#FFF8E8'); b.r(x + 2, y - 1, x + 2, y, '#FFF8E8')
    return ('<g class="st1" opacity="0">%s</g><g class="st2" opacity="0">%s</g>' % (a.svg(ox, oy, sc), b.svg(ox, oy, sc)))


def desk(ox, oy, sc=3):
    """cena: mesinha de madeira com abajur, livro aberto, caneca e plantinha sobre um tapete."""
    c = Cv()
    c.e(22, 44, 19.5, 4.6, '#C8A860'); c.e(22, 44, 18.3, 3.8, '#E2C98A'); c.e(22, 44, 13, 2.6, '#EBD8A0')
    c.r(7, 37, 9, 43, OL); c.r(8, 37, 8, 42, WD); c.r(35, 37, 37, 43, OL); c.r(36, 37, 36, 42, WD)
    c.o(7, 30, 37, 37, WM)
    for x0 in (10, 24):
        c.o(x0, 31, x0 + 10, 35, '#9A6A44'); c.r(x0 + 5, 33, x0 + 6, 33, YL)
    c.o(5, 26, 39, 30, WL); c.r(6, 27, 38, 27, '#D09A66'); c.r(6, 29, 38, 29, WM)
    # abajur
    c.r(8, 24, 12, 25, YD); c.r(9, 23, 11, 23, YD); c.r(10, 12, 10, 22, YD); c.r(10, 11, 16, 11, YD)
    c.o(14, 12, 21, 17, YL); c.r(15, 13, 20, 13, YH); c.r(15, 16, 20, 16, YD)
    # livro aberto
    c.o(16, 22, 29, 26, CR); c.r(22, 23, 23, 25, '#C8A860')
    for yy in (23, 25):
        c.r(18, yy, 21, yy, '#C8A860'); c.r(24, yy, 27, yy, '#C8A860')
    # caneca
    _mug(c, 31, 21)
    # plantinha no chao
    _plant(c, 36, 33)
    glow = Cv(); glow.e(17, 17, 8, 7, '#FFE9A0')
    out = c.svg(ox, oy, sc) + '<g class="glow" opacity=".16">%s</g>' % glow.svg(ox, oy, sc) + _steam(32, 18, sc, ox, oy)
    return out, CSS


def corner(ox, oy, sc=3):
    """cantinho: prateleira com livros, plantinha e caneca com vapor."""
    c = Cv()
    c.o(0, 19, 33, 22, WL); c.r(1, 20, 32, 20, '#D09A66'); c.r(1, 22, 32, 22, WM)
    c.o(2, 16, 11, 18, '#8A5AA8'); c.o(3, 13, 12, 15, '#C8553D'); c.o(2, 10, 11, 12, '#4A8C84')
    _plant(c, 15, 5)
    _mug(c, 26, 14)
    return c.svg(ox, oy, sc) + _steam(27, 11, sc, ox, oy), CSS


def plant(ox, oy, sc=2):
    c = Cv()
    _plant(c, 0, 0)
    return c.svg(ox, oy, sc)
