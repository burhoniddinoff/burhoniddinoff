#!/usr/bin/env python3
"""Profil rasmlari — faqat stdlib, har kuni GitHub Actions ishga tushiradi (.github/workflows/stats.yml).
  assets/card-*.svg   terminal karta: ASCII personaj, tanishuv, jonli raqamlar
  assets/city-*.svg   so'nggi 26 hafta 3D shahar + tillar ulushi
  assets/snake-*.svg  o'sha kunlarni yeb chiqadigan ilon
Manba: GitHub'ning o'z hissa kalendari (private hissalar soni ham kiradi), assets/lang.json, assets/wakatime.json, assets/ascii.json.
python3 tools/profile_card.py [--html contributions.html] [--out assets]
"""
import datetime, html as H, json, math, os, re, sys, urllib.request

USER = 'burhoniddinoff'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEEKS = 26
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
THEMES = {
    'dark': dict(bg='#0d1117', panel='#161b22', border='#30363d', fg='#e6edf3', muted='#8b949e', accent='#58a6ff',
                 green='#3fb950', key='#ffa657', dots='#3d444d', levels=['#1b222b', '#443c86', '#7d58ad', '#cc6f9c', '#f7a981'], hero='#f7a981', snake='#8fd3ff',
                 ascii=dict(m='#ffe9b8', k='#b39c74', h='#6f7fe8', i='#c3ccff', b='#4a58b8', r='#ff7b8b', c='#a78bfa', o='#ffb7a0', g='#5a4a8e', s='#8b949e')),
    'light': dict(bg='#ffffff', panel='#f6f8fa', border='#d0d7de', fg='#1f2328', muted='#59636e', accent='#0969da',
                  green='#1a7f37', key='#953800', dots='#c4ccd4', levels=['#e9edf1', '#c5bdf0', '#9a86dd', '#c868a6', '#e8637c'], hero='#c2255c', snake='#0969da',
                  ascii=dict(m='#e0a63a', k='#eed9a8', h='#1b2244', i='#5266c9', b='#3a4f98', r='#d6336c', c='#262c47', o='#f0637a', g='#5aa06f', s='#afb8c1')),
}
LANG_COLORS = {'Python': '#3572A5', 'JavaScript': '#e3c93b', 'HTML': '#e34c26', 'CSS': '#663399', 'PowerShell': '#5391FE',
               'C#': '#178600', 'Shell': '#89e051', 'TypeScript': '#3178c6', '1C': '#ffcc00', 'Kotlin': '#A97BFF',
               'Java': '#b07219', 'XML': '#0060ac', 'Other': '#6e7681'}


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default


def calendar(src=None):
    if src:
        h = open(src, encoding='utf-8').read()
    else:
        req = urllib.request.Request('https://github.com/users/%s/contributions' % USER, headers={'User-Agent': 'profile-card'})
        h = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
    cells = dict(re.findall(r'data-date="([\d-]+)"\s+id="([^"]+)"', h))
    levels = dict(re.findall(r'data-date="([\d-]+)"\s+id="[^"]+"[^>]*data-level="(\d)"', h))
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', h))
    days = {}
    for d, i in cells.items():
        m = re.match(r'([\d,]+)', tips.get(i, ''))
        days[d] = (int(m.group(1).replace(',', '')) if m else 0, int(levels.get(d, 0)))
    if len(days) < 300:
        raise SystemExit("kalendar o'qilmadi (%d kun)" % len(days))
    return dict(sorted(days.items()))


def stats(days):
    ds = list(days)
    vals = [days[d][0] for d in ds]
    i = len(vals) - 1
    if vals[i] == 0:  # bugun hali 0 bo'lsa seriya kechadan sanaladi
        i -= 1
    cur = 0
    while i >= 0 and vals[i] > 0:
        cur += 1; i -= 1
    best = run = 0
    for v in vals:
        run = run + 1 if v else 0
        best = max(best, run)
    top = max(range(len(vals)), key=lambda k: vals[k])
    return dict(total=sum(vals), active=sum(1 for v in vals if v), cur=cur, best=best, top_n=vals[top], top_d=ds[top],
                month=sum(days[d][0] for d in ds if d.startswith(ds[-1][:7])), last30=sum(vals[-30:]), today=ds[-1])


def fmt(n):
    return '{:,}'.format(n).replace(',', ' ')


def day(s, f='%d %b'):
    return datetime.date.fromisoformat(s).strftime(f)


def weeks(days):
    """So'nggi 26 hafta: [(hafta, kun 0=yakshanba, sana, soni, daraja)]"""
    last = datetime.date.fromisoformat(list(days)[-1])
    d = last - datetime.timedelta(days=(last.weekday() + 1) % 7 + (WEEKS - 1) * 7)
    out = []
    while d <= last:
        n, lv = days.get(d.isoformat(), (0, 0))
        out.append((len(out) // 7, len(out) % 7, d, n, lv))
        d += datetime.timedelta(days=1)
    return out


def frame(t, w, h, label, title=None, css=''):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, w, h, H.escape(label, quote=True)),
         '<style>text{font-family:%s;fill:%s}.m{fill:%s}.a{fill:%s}.g{fill:%s}.k{fill:%s}.b{font-weight:600}%s</style>' % (MONO, t['fg'], t['muted'], t['accent'], t['green'], t['key'], css),
         '<rect x=".5" y=".5" width="%d" height="%d" rx="12" fill="%s" stroke="%s"/>' % (w - 1, h - 1, t['bg'], t['border'])]
    if title:
        o.append('<path d="M.5 12.5a12 12 0 0 1 12-12h%da12 12 0 0 1 12 12v22.5h-%dz" fill="%s"/><path d="M0 35h%d" stroke="%s"/>' % (w - 25, w - 1, t['panel'], w, t['border']))
        for k, c in enumerate(['#ff5f57', '#febc2e', '#28c840']):
            o.append('<circle cx="%d" cy="18" r="5.5" fill="%s"/>' % (22 + k * 18, c))
        o.append('<text x="%d" y="22.5" font-size="12" class="m" text-anchor="middle">%s</text>' % (w // 2, H.escape(title)))
    return o


# ---------- terminal karta ----------
def ascii_art():
    """assets/ascii.json (oy, bola, mushuk): har katak rang guruhi -> [(belgi, guruh)]."""
    ramp = dict(m='::;:', k='.', h='@%#@', i='*', b='#%*#', r='O', c='@', o='+', g='=-', s='.*+')
    out = []
    for y, row in enumerate(json.load(open(os.path.join(ROOT, 'assets', 'ascii.json'), encoding='utf-8'))):
        out.append([(' ' if c == ' ' else ramp[c][(x * 7 + y * 5) % len(ramp[c])], c) for x, c in enumerate(row)])
    return out


def card(days, st, t):
    W, Hh = 900, 478
    o = frame(t, W, Hh, 'Abdulqodir, Andijan, Uzbekistan. %s contributions in the last year, %d active days, current streak %d days.'
              % (fmt(st['total']), st['active'], st['cur']), 'abdulqodir@andijan: ~',
              '.cur{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}@media (prefers-reduced-motion:reduce){.cur{animation:none}}')
    o.append('<text x="26" y="62" font-size="13"><tspan class="g">$</tspan> whoami --full</text>')
    for r, line in enumerate(ascii_art()):
        s, i = '', 0
        while i < len(line):
            j = i
            while j < len(line) and (line[j][1] == line[i][1] or line[j][0] == ' ') and (line[i][0] != ' ' or line[j][0] == ' '):
                j += 1
            txt = H.escape(''.join(c for c, _ in line[i:j])).replace(' ', '\u00a0')
            s += txt if line[i][0] == ' ' else '<tspan fill="%s">%s</tspan>' % (t['ascii'][line[i][1]], txt)
            i = j
        o.append('<text x="26" y="%.1f" font-size="8.6" font-weight="700" textLength="324" lengthAdjust="spacingAndGlyphs" xml:space="preserve">%s</text>' % (82 + r * 8.5, s))

    X0, X1, y = 384, 872, 62

    def head(s):
        nonlocal y
        o.append('<text x="%d" y="%d" font-size="13" class="b">%s</text><path d="M%d %dH%d" stroke="%s"/>' % (X0, y, s, X0 + len(s) * 8 + 8, y - 4, X1, t['dots']))
        y += 21

    def row(k, v, x0=X0, x1=X1, cls='', step=True):
        nonlocal y
        a, b = x0 + (len(k) + 1) * 7.9 + 5, x1 - len(v) * 7.9 - 6
        o.append('<text x="%d" y="%d" font-size="13"><tspan class="k">%s</tspan><tspan class="m">:</tspan></text>' % (x0, y, k))
        if b - a > 6:
            o.append('<path d="M%.1f %dH%.1f" stroke="%s" stroke-width="1.5" stroke-dasharray="1.5 6"/>' % (a, y - 3, b, t['dots']))
        o.append('<text x="%d" y="%d" font-size="13" text-anchor="end" class="%s">%s</text>' % (x1, y, cls, H.escape(v)))
        if step:
            y += 20.5

    def pair(k1, v1, k2, v2, c1='', c2=''):
        m = (X0 + X1) // 2
        row(k1, v1, X0, m - 12, 'b ' + c1, False)
        row(k2, v2, m + 12, X1, 'b ' + c2)
    head('abdulqodir@andijan')
    row('Location', 'Andijan, Uzbekistan')
    row('Coding since', '2022')
    row('Builds', 'Telegram bots, web apps, Windows tools')
    y += 9
    row('Languages.Now', 'Python, JavaScript, PowerShell, C#')
    row('Languages.Before', 'Kotlin, Java')
    row('Backend', 'FastAPI, aiogram, SQLite, Linux')
    row('Frontend', 'React, Telegram Mini Apps')
    row('Integrations', 'Google Sheets, Hikvision, 1C')
    y += 11
    head('Contact')
    row('Telegram', '@brxnw')
    row('LinkedIn', 'in/brxnw')
    row('LeetCode', 'brxnw')
    y += 11
    head('GitHub, last 12 months')
    pair('Contributions', fmt(st['total']), 'Active days', str(st['active']), 'a')
    pair('Streak now', '%d days' % st['cur'], 'Longest', '%d days' % st['best'], 'g')
    pair('Last 30 days', fmt(st['last30']), 'Best day', '%s, %s' % (fmt(st['top_n']), day(st['top_d'])))
    o.append('<text x="26" y="%d" font-size="13"><tspan class="g">$</tspan> <tspan class="cur">▋</tspan></text>' % (Hh - 20))
    o.append('<text x="%d" y="%d" font-size="11" class="m" text-anchor="end">updated %s, private work included</text></svg>' % (X1, Hh - 16, day(st['today'], '%d %b %Y')))
    return '\n'.join(o) + '\n'


# ---------- 3D shahar ----------
def shade(c, k):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    v = [round(x * k) if k <= 1 else round(x + (255 - x) * (k - 1)) for x in v]
    return '#%02x%02x%02x' % tuple(v)


def shares(langs):
    """1% dan kichiklari 'Other' ga yig'iladi."""
    tot = sum(langs.values()) or 1
    small = sum(v for k, v in langs.items() if v / tot < 0.01 or k == 'Other')
    items = sorted(((k, v / tot) for k, v in langs.items() if v / tot >= 0.01 and k != 'Other'), key=lambda kv: -kv[1])
    if small / tot >= 0.005:
        items.append(('Other', small / tot))
    return items


def city(days, st, t, langs, waka):
    W, Hh = 900, 560
    cells = weeks(days)
    o = frame(t, W, Hh, '3D view of the last 26 weeks of GitHub contributions, %s this month. Languages: %s.' % (
        fmt(st['month']), ', '.join('%s %.0f%%' % (k, 100 * v) for k, v in shares(langs))))
    a, b, cx, cy = 21.5, 9.6, 190, 96
    P = lambda w, d, z=0: '%.1f %.1f' % (cx + (w - d) * a, cy + (w + d) * b - z)
    g = .07
    for w, d, date, n, lv in sorted(cells, key=lambda c: (c[0] + c[1], c[0])):
        c = t['levels'][lv]
        h = 3 if n == 0 else 7 + 11.5 * math.log2(1 + n)
        w0, w1, d0, d1 = w + g, w + 1 - g, d + g, d + 1 - g
        o.append('<g><title>%s: %d</title><path d="M%sL%sL%sL%sZ" fill="%s"/><path d="M%sL%sL%sL%sZ" fill="%s"/><path d="M%sL%sL%sL%sZ" fill="%s"/></g>' % (
            date.isoformat(), n,
            P(w0, d1, h), P(w1, d1, h), P(w1, d1), P(w0, d1), shade(c, .78),
            P(w1, d1, h), P(w1, d0, h), P(w1, d0), P(w1, d1), shade(c, .58),
            P(w0, d0, h), P(w1, d0, h), P(w1, d1, h), P(w0, d1, h), shade(c, 1.12) if n else c))
    seen = None
    for w, d, date, n, lv in cells:
        if d == 6 and date.month != seen and (seen is not None or date.day < 20):
            x, y = cx + (w - 7) * a, cy + (w + 7) * b
            o.append('<text x="%.1f" y="%.1f" font-size="12" class="m" text-anchor="middle">%s</text>' % (x + 8, y + 20, date.strftime('%b')))
        if d == 6:
            seen = date.month
    # o'ng yuqori burchak: asosiy raqam
    o.append('<text x="872" y="50" font-size="13" class="m" text-anchor="end">contributions this month</text>'
             '<text x="872" y="92" font-size="40" class="b" style="fill:%s" text-anchor="end">%s</text>'
             '<text x="872" y="118" font-size="13" class="m" text-anchor="end">last 26 weeks, one tower per day</text>' % (t['hero'], fmt(st['month'])))
    o.append('<path d="M26 452H874" stroke="%s"/>' % t['border'])
    bw = W - 52
    for n, (title, data) in enumerate((('code in my repositories', langs), ('all-time coding hours, WakaTime', waka))):
        by, lx = 484 + n * 44, 26
        for name, v in shares(data):
            label = '%s %.0f%%' % (name, 100 * v)
            o.append('<circle cx="%.1f" cy="%d" r="4.5" fill="%s"/><text x="%.1f" y="%d" font-size="12">%s</text>' % (
                lx + 4.5, by - 13, LANG_COLORS.get(name, '#6e7681'), lx + 15, by - 9, H.escape(label)))
            lx += 15 + len(label) * 7.3 + 20
        o.append('<text x="%d" y="%d" font-size="12" class="m" text-anchor="end">%s</text>' % (W - 26, by - 9, title))
        o.append('<clipPath id="b%d"><rect x="26" y="%d" width="%d" height="8" rx="4"/></clipPath><g clip-path="url(#b%d)">' % (n, by, bw, n))
        bx = 26.0
        for name, v in shares(data):
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="8" fill="%s"/>' % (bx, by, bw * v + .5, LANG_COLORS.get(name, '#6e7681')))
            bx += bw * v
        o.append('</g>')
    o.append('</svg>')
    return '\n'.join(o) + '\n'


# ---------- ilon ----------
def snake(days, t):
    S, G, X, Y = 25, 6, 48, 20
    pit = S + G
    cells = {(w, d): (date, n, lv) for w, d, date, n, lv in weeks(days)}
    W, Hh = X * 2 + WEEKS * pit - G, Y * 2 + 7 * pit - G
    route = [(w, d) for d in range(7) for w in (range(WEEKS) if d % 2 == 0 else reversed(range(WEEKS)))]
    path = [(-2, 0)] + route + [(WEEKS + 1, 6)]
    step = .085
    dur = (len(path) + 14) * step
    c = lambda p: (X + p[0] * pit + S / 2, Y + p[1] * pit + S / 2)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="A snake eating the last 26 weeks of contributions">' % (W, Hh, W, Hh)]
    for (w, d), (date, n, lv) in cells.items():
        at = (path.index((w, d)) + 1) * step / dur
        eat = '' if lv == 0 else '<animate attributeName="fill" dur="%.2fs" repeatCount="indefinite" calcMode="discrete" keyTimes="0;%.4f;.985;1" values="%s;%s;%s;%s"/>' % (
            dur, at, t['levels'][lv], t['levels'][0], t['levels'][lv], t['levels'][lv])
        o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="5" fill="%s">%s</rect>' % (X + w * pit, Y + d * pit, S, S, t['levels'][lv], eat))
    d = 'M' + 'L'.join('%.1f %.1f' % c(p) for p in path)
    frac = (len(path) - 1) * step / dur
    n = 7
    for k in reversed(range(n)):
        r = 12.5 - k * 1.05
        eyes = '' if k else '<circle cx="4.5" cy="-4.5" r="2.3" fill="#fff"/><circle cx="4.5" cy="4.5" r="2.3" fill="#fff"/><circle cx="5.2" cy="-4.5" r="1.1"/><circle cx="5.2" cy="4.5" r="1.1"/>'
        lag = k * .62 * step / dur
        o.append('<g transform="translate(%.1f %.1f)"><animateMotion dur="%.2fs" repeatCount="indefinite" rotate="auto" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;%.4f;%.4f;1" path="%s"/>'
                 '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>%s</g>' % (
                     0, 0, dur, lag, frac + lag, d, -r, -r, 2 * r, 2 * r, r * .62, t['snake'], eyes))
    o.append('</svg>')
    return '\n'.join(o) + '\n'


def main():
    days = calendar(arg('--html'))
    st = stats(days)
    langs, waka = (json.load(open(os.path.join(ROOT, 'assets', f), encoding='utf-8')) for f in ('lang.json', 'wakatime.json'))
    out = arg('--out', os.path.join(ROOT, 'assets'))
    os.makedirs(out, exist_ok=True)
    for name, t in THEMES.items():
        for part, svg in (('card', card(days, st, t)), ('city', city(days, st, t, langs, waka)), ('snake', snake(days, t))):
            open(os.path.join(out, '%s-%s.svg' % (part, name)), 'w', encoding='utf-8', newline='\n').write(svg)
    print(json.dumps(st))


if __name__ == '__main__':
    main()
