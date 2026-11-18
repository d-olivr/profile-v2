#!/usr/bin/env python3
"""(dev) gera icons_data.py: logos do simple-icons (CC0) rasterizados em 16x16 pixels.
uso: npm pack simple-icons && tar xzf simple-icons-*.tgz && python make_icons.py package/icons
precisa de cairosvg + pillow (so para gerar; o build normal nao precisa)."""
import io, sys, pathlib
import cairosvg
from PIL import Image

SLUGS = {"Python": "python", "Go": "go", "C": "c", "Java": "openjdk", "HTML": "html5", "CSS": "css",
         "JavaScript": "javascript", "Pandas": "pandas", "NumPy": "numpy", "Scikit-learn": "scikitlearn",
         "PyTorch": "pytorch", "LangChain": "langchain", "Keras": "keras", "Docker": "docker", "Git": "git",
         "MySQL": "mysql", "Databricks": "databricks"}


def raster(svg_path, inner=14, size=16):
    png = cairosvg.svg2png(url=str(svg_path), output_width=inner * 8, output_height=inner * 8)
    a = Image.open(io.BytesIO(png)).convert('RGBA').split()[3].resize((inner, inner), Image.BOX)
    off = (size - inner) // 2
    g = [['.'] * size for _ in range(size)]
    for y in range(inner):
        for x in range(inner):
            if a.getpixel((x, y)) >= 110:
                g[y + off][x + off] = '#'
    return [''.join(r) for r in g]


def grid():
    return [['.'] * 16 for _ in range(16)]


def powerbi():
    g = grid()
    for (c0, r0) in ((2, 9), (6, 5), (10, 2)):
        for r in range(r0, 14):
            for c in range(c0, c0 + 3):
                g[r][c] = '#'
    return [''.join(r) for r in g]


def sql():
    g = grid()
    for r in range(2, 14):
        for c in range(3, 13):
            g[r][c] = '#'
    for c in (3, 12):
        g[2][c] = g[13][c] = '.'
    for r in (5, 9):
        for c in range(3, 13):
            g[r][c] = '.'
    for c in (4, 11):
        g[5][c] = g[9][c] = '#'
    return [''.join(r) for r in g]


if __name__ == '__main__':
    src = pathlib.Path(sys.argv[1])
    out = {k: raster(src / (v + '.svg')) for k, v in SLUGS.items()}
    out["Power BI"], out["SQL"] = powerbi(), sql()
    with open(pathlib.Path(__file__).with_name('icons_data.py'), 'w') as f:
        f.write('"""gerado por make_icons.py (logos: simple-icons, CC0)."""\nICONS = {\n')
        for k, rows in out.items():
            f.write('    %r: [\n%s    ],\n' % (k, ''.join('        %r,\n' % r for r in rows)))
        f.write('}\n')
    print('ok', len(out))
