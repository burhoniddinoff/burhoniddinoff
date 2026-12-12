#!/usr/bin/env python3
"""Profil statistikasi kartasi (assets/stats.svg) — faqat stdlib.
GitHub'ning o'z hissa kalendaridan (private hissalar soni ham kiradi) va assets/lang.json dan yig'iladi.
python3 profile_card.py [--html contributions.html] [--out assets/stats.svg]
"""
import json, os, re, sys, datetime, urllib.request, html as H

USER = 'burhoniddinoff'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG, PANEL, BORDER = '#0d1117', '#161b22', '#30363d'
FG, MUTED, ACCENT, GREEN = '#e6edf3', '#8b949e', '#58a6ff', '#3fb950'
LEVELS = ['#161b22', '#0e4429', '#006d32', '#26a641', '#39d353']
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
LANG_COLORS = {'Python': '#3572A5', 'JavaScript': '#f1e05a', 'HTML': '#e34c26', 'CSS': '#663399',
               'PowerShell': '#5391FE', 'Shell': '#89e051', 'TypeScript': '#3178c6', '1C': '#ffcc00',
               'Kotlin': '#A97BFF', 'Other': '#6e7681'}


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default


def calendar(src=None):
    if src:
        h = open(src, encoding='utf-8').read()
    else:
        req = urllib.request.Request('https://github.com/users/%s/contributions' % USER,
                                     headers={'User-Agent': 'profile-card'})
        h = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
    cells = dict(re.findall(r'data-date="([\d-]+)"\s+id="([^"]+)"', h))
    levels = dict(re.findall(r'data-date="([\d-]+)"\s+id="[^"]+"[^>]*data-level="(\d)"', h))
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', h))
    days = {}
    for d, i in cells.items():
        m = re.match(r'(\d+)', tips.get(i, ''))
        days[d] = (int(m.group(1)) if m else 0, int(levels.get(d, 0)))
    if len(days) < 300:
        raise SystemExit('kalendar o\'qilmadi (%d kun)' % len(days))
    return dict(sorted(days.items()))


def stats(days):
    ds = list(days)
    vals = [days[d][0] for d in ds]
    total = sum(vals)
    active = sum(1 for v in vals if v)
    # joriy seriya: bugun hali 0 bo'lsa kechadan sanaladi
    i = len(vals) - 1
    if vals[i] == 0:
        i -= 1
    cur = 0
    while i >= 0 and vals[i] > 0:
        cur += 1; i -= 1
    best = run = 0
    for v in vals:
        run = run + 1 if v else 0
        best = max(best, run)
    top = max(range(len(vals)), key=lambda k: vals[k])
    month = ds[-1][:7]
    this_month = sum(days[d][0] for d in ds if d.startswith(month))
    last30 = sum(vals[-30:])
    return dict(total=total, active=active, cur=cur, best=best, top_n=vals[top], top_d=ds[top],
                month=this_month, last30=last30, today=ds[-1])


def fmt(n):
    return '{:,}'.format(n).replace(',', ' ')


def svg(days, st, langs):
    W, Hh = 900, 360
    o = []
    add = o.append
    add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
        'aria-label="GitHub activity: %s contributions in the last year">' % (W, Hh, W, Hh, fmt(st['total'])))
    add('<style>text{font-family:%s}.t{fill:%s}.m{fill:%s}.a{fill:%s}.g{fill:%s}'
        '.cur{animation:b 1.1s steps(1) infinite}@keyframes b{50%%{opacity:0}}'
        '@media (prefers-reduced-motion:reduce){.cur{animation:none}}</style>' % (MONO, FG, MUTED, ACCENT, GREEN))
    add('<rect x=".5" y=".5" width="%d" height="%d" rx="12" fill="%s" stroke="%s"/>' % (W - 1, Hh - 1, BG, BORDER))
    # sarlavha paneli
    add('<path d="M.5 12.5a12 12 0 0 1 12-12h%d a12 12 0 0 1 12 12v22.5h-%dz" fill="%s"/>' % (W - 25, W - 1, PANEL))
    add('<line x1="0" y1="35" x2="%d" y2="35" stroke="%s"/>' % (W, BORDER))
    for k, c in enumerate(['#ff5f57', '#febc2e', '#28c840']):
        add('<circle cx="%d" cy="18" r="5.5" fill="%s"/>' % (22 + k * 18, c))
    add('<text x="%d" y="22.5" font-size="12" class="m" text-anchor="middle">abdulqodir@andijan: ~/github</text>' % (W // 2))

    # chap: terminal
    x, y = 26, 66
    def line(txt, cls='t', size=13, dy=21):
        nonlocal y
        add('<text x="%d" y="%d" font-size="%d" class="%s" xml:space="preserve">%s</text>' % (x, y, size, cls, txt))
        y += dy
    line('<tspan class="g">$</tspan> whoami')
    line('Abdulqodir <tspan class="m">— Telegram bots · web apps · 1C automation</tspan>', dy=30)
    line('<tspan class="g">$</tspan> gh activity --last-year')
    rows = [('contributions', fmt(st['total']), 'a'), ('active days', str(st['active']), 't'),
            ('current streak', '%d %s' % (st['cur'], 'day' if st['cur'] == 1 else 'days'), 'g'),
            ('longest streak', '%d days' % st['best'], 't'),
            ('last 30 days', fmt(st['last30']), 't'),
            ('best day', '%s  %s' % (fmt(st['top_n']), datetime.date.fromisoformat(st['top_d']).strftime('%d %b')), 't')]
    for k, v, cls in rows:
        add('<text x="%d" y="%d" font-size="13" class="m" xml:space="preserve">  %s</text>' % (x, y, k))
        add('<text x="%d" y="%d" font-size="13" font-weight="600" class="%s">%s</text>' % (x + 175, y, cls, H.escape(v)))
        y += 20
    y += 8
    add('<text x="%d" y="%d" font-size="13" class="t"><tspan class="g">$</tspan> <tspan class="cur">▋</tspan></text>' % (x, y))

    # o'ng: so'nggi 26 hafta kalendari
    ds = list(days)
    last = datetime.date.fromisoformat(ds[-1])
    start = last - datetime.timedelta(days=(last.weekday() + 1) % 7 + 25 * 7)  # yakshanbadan boshlanadi
    cx0, cy0, cell, gap = 482, 84, 12, 3
    add('<text x="%d" y="62" font-size="12" class="m">last 6 months · private work included</text>' % cx0)
    seen_month = None
    d = start
    col = 0
    while d <= last:
        r = (d.weekday() + 1) % 7
        if r == 0 and d.month != seen_month and d.day <= 7:
            add('<text x="%d" y="%d" font-size="10" class="m">%s</text>' % (cx0 + col * (cell + gap), cy0 - 6, d.strftime('%b')))
            seen_month = d.month
        n, lv = days.get(d.isoformat(), (0, 0))
        add('<rect x="%d" y="%d" width="%d" height="%d" rx="2.5" fill="%s"><title>%s: %d</title></rect>'
            % (cx0 + col * (cell + gap), cy0 + r * (cell + gap), cell, cell, LEVELS[lv], d.isoformat(), n))
        if r == 6:
            col += 1
        d += datetime.timedelta(days=1)
    ly = cy0 + 7 * (cell + gap) + 16
    add('<text x="%d" y="%d" font-size="10" class="m">less</text>' % (cx0, ly + 9))
    for k, c in enumerate(LEVELS):
        add('<rect x="%d" y="%d" width="10" height="10" rx="2" fill="%s"/>' % (cx0 + 30 + k * 14, ly, c))
    add('<text x="%d" y="%d" font-size="10" class="m">more</text>' % (cx0 + 30 + 5 * 14 + 4, ly + 9))
    add('<text x="%d" y="%d" font-size="12" class="m" text-anchor="end">this month <tspan class="a" font-weight="600">%s</tspan></text>'
        % (W - 26, ly + 9, fmt(st['month'])))

    # pastki: tillar
    by = 292
    add('<line x1="26" y1="%d" x2="%d" y2="%d" stroke="%s"/>' % (by - 18, W - 26, by - 18, BORDER))
    tot = sum(langs.values()) or 1
    small = sum(v for k, v in langs.items() if v / tot < 0.01 or k == 'Other')
    items = sorted(((k, v) for k, v in langs.items() if v / tot >= 0.01 and k != 'Other'), key=lambda kv: -kv[1])
    if small / tot >= 0.01:
        items.append(('Other', small))
    bx, bw = 26, W - 52
    for k, (name, v) in enumerate(items):
        w = bw * v / tot
        add('<rect x="%.1f" y="%d" width="%.1f" height="8" fill="%s"/>' % (bx, by, max(w, 0.5), LANG_COLORS.get(name, '#6e7681')))
        bx += w
    add('<rect x="26" y="%d" width="%d" height="8" rx="4" fill="none" stroke="%s" stroke-width="2"/>' % (by, bw, BG))
    lx = 26
    for name, v in items:
        label = '%s %.0f%%' % (name, 100 * v / tot)
        add('<circle cx="%d" cy="%d" r="4.5" fill="%s"/>' % (lx + 4, by + 27, LANG_COLORS.get(name, '#6e7681')))
        add('<text x="%d" y="%d" font-size="12" class="t">%s</text>' % (lx + 14, by + 31, H.escape(label)))
        lx += 14 + len(label) * 7.4 + 22
    add('<text x="%d" y="%d" font-size="10" class="m" text-anchor="end">updated %s · auto-generated</text>'
        % (W - 26, Hh - 12, datetime.date.fromisoformat(st['today']).strftime('%d %b %Y')))
    add('</svg>')
    return '\n'.join(o) + '\n'


def main():
    days = calendar(arg('--html'))
    st = stats(days)
    langs = json.load(open(os.path.join(ROOT, 'assets', 'lang.json'), encoding='utf-8'))
    out = arg('--out', os.path.join(ROOT, 'assets', 'stats.svg'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='\n').write(svg(days, st, langs))
    print(json.dumps(st))


if __name__ == '__main__':
    main()
