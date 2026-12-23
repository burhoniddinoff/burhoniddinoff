#!/usr/bin/env python3
"""O'zgarmaydigan rasmlar: assets/banner-*.svg (to'lqin chiziqlar va aylanayotgan piramida) va
assets/flow-*.svg (hisobot 1C hujjatiga aylanadigan yo'l). Bir marta yig'iladi: python3 tools/banner.py
"""
import math, os, colorsys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 900, 270
THEMES = {
    'dark': dict(bg=('#0d1117', '#0c1f1a'), fg='#f0f6fc', muted='#9fb0bf', accent='#3fb950', line=('#1f6feb', '#3fb950'),
                 lop=.42, border='#30363d', sat=.85, val=1.0),
    'light': dict(bg=('#ffffff', '#e4f5ea'), fg='#0b1f14', muted='#48604f', accent='#1a7f37', line=('#0969da', '#1a7f37'),
                  lop=.34, border='#d0d7de', sat=.9, val=.72),
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
STEPS, DUR = 12, 7


def waves(t):
    """Gorizontal chiziqlar piramida atrofida ko'tariladi."""
    o = []
    for i in range(23):
        y0 = 12 + i * 11.6
        pts = []
        for x in range(0, W + 1, 12):
            bump = math.exp(-((x - 712) / 150) ** 2) * math.exp(-((y0 - 150) / 95) ** 2)
            y = y0 - 34 * bump * math.cos((y0 - 150) / 40) + 3.2 * math.sin(x / 47 + i * .55) + 1.8 * math.sin(x / 19 - i * .8)
            pts.append('%d %.1f' % (x, y))
        o.append('<path d="M%s"/>' % 'L'.join(pts))
    return '<g fill="none" stroke="url(#l)" stroke-width="1" opacity="%s">%s</g>' % (t['lop'], ''.join(o))


def pyramid(t, cx=712, cy=137, R=104):
    tilt = math.radians(17)

    def proj(p, a):
        x, y, z = p
        x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        k = 1 / (1 - z * .16)
        return cx + R * x * k, cy - R * y * k, z

    def hue(h):
        r, g, b = colorsys.hsv_to_rgb(h % 1, t['sat'], t['val'])
        return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))
    ring = [(math.cos(k * math.pi / 2), 0, math.sin(k * math.pi / 2)) for k in range(4)]
    faces = []
    for up in (1, -1):
        for k in range(4):
            tri = [(0, 1.12 * up, 0), ring[k], ring[(k + 1) % 4]]
            c = [sum(v[j] for v in tri) / 3 for j in range(3)]
            nested = [[tuple(c[j] + (v[j] - c[j]) * s for j in range(3)) for v in tri] for s in (1, .74, .52, .34, .18)]
            ds, op = [], []
            for s in range(STEPS + 1):
                a = -math.pi / 2 * s / STEPS
                d = ''
                for tr in nested:
                    q = [proj(p, a) for p in tr]
                    d += 'M' + 'L'.join('%.1f %.1f' % (x, y) for x, y, _ in q) + 'Z'
                ds.append(d)
                z = proj(c, a)[2]
                op.append('%.2f' % (.16 + .84 * max(0, min(1, (z + .25) / .6))))
            h0 = (.44 if up > 0 else .62)
            c0, c1 = hue(h0 + k * .25), hue(h0 + (k - 1) * .25)
            # 90 gradusdan keyin yuz qo'shnisining o'rniga keladi, rangi ham o'shanga o'tadi
            faces.append((ds, op, c0, c1))
    o = []
    for ds, op, c0, c1 in faces:
        an = lambda name, vals: '<animate attributeName="%s" dur="%ds" repeatCount="indefinite" values="%s"/>' % (name, DUR, ';'.join(vals))
        o.append('<path d="%s" stroke="%s" stroke-opacity="%s">%s%s%s</path>' % (
            ds[0], c0, op[0], an('d', ds), an('stroke', [c0, c1]), an('stroke-opacity', op)))
    return '<g fill="none" stroke-width="1.5" stroke-linejoin="round">%s</g>' % ''.join(o)


def banner(name):
    t = THEMES[name]
    roles = ['Telegram bots', 'Web apps', '1C automation', 'Windows tools']
    n, each = len(roles), 3
    r = ''.join('<text x="74" y="196" class="r" opacity="%d">%s<animate attributeName="opacity" dur="%ds" repeatCount="indefinite" '
                'calcMode="linear" keyTimes="%s" values="%s"/></text>' % (
                    1 if i == 0 else 0, s, n * each,
                    ';'.join('%.4f' % v for v in ([0, .92 / n, 1 / n, 1 - .08 / n, 1] if i == 0 else [0, (i - .08) / n, i / n, (i + .92) / n, (i + 1) / n, 1][:6 if i < n - 1 else 5])),
                    ';'.join(['1', '1', '0', '0', '1'] if i == 0 else (['0', '0', '1', '1', '0', '0'] if i < n - 1 else ['0', '0', '1', '1', '0'])))
                for i, s in enumerate(roles))
    r = r.replace('%.4f;1;1' % 1, '1')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hey, I\'m Abdulqodir. '
            'Telegram bots, web apps, 1C automation, Windows tools.">'
            '<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset=".35" stop-color="{b0}"/><stop offset="1" stop-color="{b1}"/></linearGradient>'
            '<linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0"><stop offset=".08" stop-color="{l0}" stop-opacity="0"/>'
            '<stop offset=".62" stop-color="{l0}"/><stop offset="1" stop-color="{l1}"/></linearGradient>'
            '<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>'
            '<style>text{{font-family:{SANS};fill:{fg}}}.h{{font-size:23px;fill:{muted}}}.n{{font-size:60px;font-weight:800;letter-spacing:-1.5px}}'
            '.r,.p{{font-family:{MONO};font-size:20px}}.p{{fill:{accent};font-weight:700}}</style>'
            '<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#b)"/>{waves}</g>'
            '<rect x=".5" y=".5" width="{W1}" height="{H1}" rx="13.5" fill="none" stroke="{border}"/>{pyr}'
            '<text x="46" y="86" class="h">Hey 👋, I\'m</text><text x="43" y="146" class="n">Abdulqodir</text>'
            '<text x="46" y="196" class="p">&gt;</text>{r}</svg>\n').format(
        W=W, H=H, W1=W - 1, H1=H - 1, b0=t['bg'][0], b1=t['bg'][1], l0=t['line'][0], l1=t['line'][1], fg=t['fg'], muted=t['muted'],
        accent=t['accent'], border=t['border'], SANS=SANS, MONO=MONO, waves=waves(t), pyr=pyramid(t), r=r)


def flow(name):
    t = THEMES[name]
    dark = name == 'dark'
    box, red = ('#161b22', '#f85149') if dark else ('#f6f8fa', '#cf222e')
    bg, blue = t['bg'][0], t['line'][0] if not dark else '#58a6ff'
    B = [  # x, y, en, sarlavha, izoh, rang
        (26, 26, 164, 'Telegram', 'PDF reports', blue), (26, 104, 164, 'Google Sheets', 'daily tables', blue), (26, 182, 164, 'E-invoices', 'incoming, outgoing', blue),
        (242, 104, 128, 'Python', 'reads the source', t['accent']), (420, 104, 128, 'Check', 'do totals match?', t['accent']),
        (420, 200, 128, 'Stop', 'show the gap', red), (600, 104, 112, '1C', 'via OData', t['accent']),
        (762, 104, 112, 'Read back', 'and compare', t['accent']), (762, 200, 112, 'Done', 'report sent', t['accent'])]
    L = [('M190 53C220 53 212 131 242 131', blue, 0), ('M190 131H242', blue, .5), ('M190 209C220 209 212 131 242 131', blue, 1),
         ('M370 131H420', t['accent'], 1.4), ('M548 131H600', t['accent'], 2.2), ('M712 131H762', t['accent'], 3), ('M818 158V200', t['accent'], 3.8), ('M484 158V200', red, None)]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="280" viewBox="0 0 900 280" role="img" aria-label="Telegram PDFs, Google Sheets and e-invoices go to a Python '
         'parser, totals are checked, the document is written to 1C through OData, read back and compared, then a report is sent. If totals do not match, it stops.">'
         '<style>text{font-family:%s;text-anchor:middle}.h{font-size:15px;font-weight:700;fill:%s}.m{font-size:12px;fill:%s}</style>'
         '<rect x=".5" y=".5" width="899" height="279" rx="12" fill="%s" stroke="%s"/>' % (MONO, t['fg'], t['muted'], bg, t['border'])]
    for d, c, at in L:
        o.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.6" stroke-opacity=".55"%s/>' % (d, c, ' stroke-dasharray="4 4"' if at is None else ''))
        if at is not None:  # nuqta yo'l bo'ylab yuradi, butun aylanish 5 s
            k0, k1 = at / 5, (at + .8) / 5
            o.append('<circle r="4" fill="%s" opacity="0"><animateMotion dur="5s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;%.3f;%.3f;1" path="%s"/>'
                     '<animate attributeName="opacity" dur="5s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;%.3f;%.3f;1" values="%s;1;0;0"/></circle>' % (
                         c, k0, k1, d, k0, k1, 1 if at == 0 else 0))
    o.append('<text x="574" y="122" class="m">yes</text><text x="500" y="184" class="m">no</text>')
    for x, y, w, h, m, c in B:
        o.append('<rect x="%d" y="%d" width="%d" height="54" rx="9" fill="%s" stroke="%s" stroke-width="1.4"/><text x="%d" y="%d" class="h">%s</text><text x="%d" y="%d" class="m">%s</text>' % (
            x, y, w, box, c, x + w // 2, y + 23, h, x + w // 2, y + 41, m))
    return ''.join(o) + '</svg>\n'


if __name__ == '__main__':
    for name in THEMES:
        for part, make in (('banner', banner), ('flow', flow)):
            p = os.path.join(ROOT, 'assets', '%s-%s.svg' % (part, name))
            open(p, 'w', encoding='utf-8', newline='\n').write(make(name))
            print(p, os.path.getsize(p))
