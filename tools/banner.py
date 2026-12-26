#!/usr/bin/env python3
"""assets/banner-*.svg (manzara, tools/scene.py) va assets/flow-*.svg (sxema).
Bannerni har kuni profile_card.py sanaga qarab chizadi, sxema o'zgarmaydi: python3 tools/banner.py
"""
import datetime, os
from scene import scene, W, H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
FLOW = {
    'dark': dict(bg='#0d1117', fg='#f0f6fc', muted='#9fb0bf', accent='#a78bfa', blue='#58a6ff', border='#30363d'),
    'light': dict(bg='#ffffff', fg='#1f2328', muted='#59636e', accent='#7048c6', blue='#0969da', border='#d0d7de'),
}
ROLES = ['Telegram bots', 'Web apps', 'Windows tools', 'Android']


def rotate(i, n, each=3):
    """i-yozuv o'z navbatida ko'rinadi: silliq kiradi va chiqadi."""
    f = .08 / n
    kt = [0, i / n, i / n + f, (i + 1) / n - f, (i + 1) / n, 1]
    v = [0, 0, 1, 1, 0, 0]
    if i == 0:
        kt, v = [0, 1 / n - f, 1 / n, 1 - f, 1], [1, 1, 0, 0, 1]
    elif i == n - 1:
        kt, v = [0, i / n, i / n + f, 1 - f, 1], [0, 0, 1, 1, 0]
    return '<animate attributeName="opacity" dur="%ds" repeatCount="indefinite" keyTimes="%s" values="%s"/>' % (n * each, ';'.join('%.4g' % k for k in kt), ';'.join(map(str, v)))


def banner(name, day):
    """Dekabr-fevralda qishki manzara, qolgan paytda olcha gulbarglari (yoz va kuz hali chizilmagan)."""
    defs, art, p = scene(name, day.month in (12, 1, 2))
    roles = ''.join('<text x="50" y="160" class="r" opacity="%d">%s%s</text>' % (i == 0, r, rotate(i, len(ROLES))) for i, r in enumerate(ROLES))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="Abdulqodir. %s.">'
            '<defs>%s<clipPath id="fr"><rect width="%d" height="%d" rx="14"/></clipPath></defs>'
            '<style>text{font-family:%s;fill:%s}.s{font-size:16px;fill:%s;letter-spacing:.4px}.n{font-size:62px;font-weight:800;letter-spacing:-1.8px}.r{font-family:%s;font-size:19px;fill:%s}</style>'
            '<g clip-path="url(#fr)">%s</g><rect x=".5" y=".5" width="%d" height="%d" rx="13.5" fill="none" stroke="%s"/>'
            '<text x="50" y="62" class="s">Andijan, Uzbekistan</text><text x="46" y="122" class="n">Abdulqodir</text>%s</svg>\n') % (
        W, H, W, H, ', '.join(ROLES), defs, W, H, SANS, p['fg'], p['sub'], MONO, p['accent'], art, W - 1, H - 1, p['border'], roles)


def flow(name):
    dark = name == 'dark'
    t = FLOW[name]
    box, red = ('#161b22', '#f85149') if dark else ('#f6f8fa', '#cf222e')
    bg, blue = t['bg'], t['blue']
    B = [  # x, y, en, sarlavha, izoh, rang
        (26, 26, 164, 'Telegram', 'PDF reports', blue), (26, 104, 164, 'Google Sheets', 'daily tables', blue), (26, 182, 164, 'E-invoices', 'incoming, outgoing', blue),
        (242, 104, 128, 'Python', 'reads the source', t['accent']), (420, 104, 128, 'Check', 'do totals match?', t['accent']),
        (420, 200, 128, 'Stop', 'nothing written', red), (600, 104, 112, 'Ledger', 'via OData', t['accent']),
        (762, 104, 112, 'Read back', 'and compare', t['accent']), (762, 200, 112, 'Done', 'report sent', t['accent'])]
    L = [('M190 53C220 53 212 131 242 131', blue, 0), ('M190 131H242', blue, .5), ('M190 209C220 209 212 131 242 131', blue, 1),
         ('M370 131H420', t['accent'], 1.4), ('M548 131H600', t['accent'], 2.2), ('M712 131H762', t['accent'], 3), ('M818 158V200', t['accent'], 3.8), ('M484 158V200', red, None)]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="280" viewBox="0 0 900 280" role="img" aria-label="Telegram PDFs, Google Sheets and e-invoices go to a Python '
         'parser, totals are checked, the document is written to the ledger through OData, read back and compared, then a report is sent. If totals do not match, it stops.">'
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
    today = datetime.date.today()
    os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
    for name in ('dark', 'light'):
        for part, make in (('banner', lambda n: banner(n, today)), ('flow', flow)):
            q = os.path.join(ROOT, 'assets', '%s-%s.svg' % (part, name))
            open(q, 'w', encoding='utf-8', newline='\n').write(make(name))
            print(q, os.path.getsize(q))
