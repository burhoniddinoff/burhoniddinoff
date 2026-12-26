#!/usr/bin/env python3
"""Profil rasmlari — faqat stdlib, har kuni GitHub Actions ishga tushiradi (.github/workflows/stats.yml).
  assets/banner-*.svg  fasl manzarasi (tools/banner.py), sanaga qarab o'zi almashadi
  assets/card-*.svg    terminal karta: ASCII personaj, tanishuv, o'tgan hafta, jonli raqamlar
  assets/city-*.svg    so'nggi haftalar 3D shahar + tillar ulushi
  assets/year-*.svg    yil bitta rasmda
Hammasining telefon uchun alohida chizilgan *-phone-*.svg nusxasi bor: keng rasm telefonda uch baravar kichrayib, o'qilmaydi.
Manba: GitHub'ning o'z hissa kalendari (private hissalar soni ham kiradi) va assets/ dagi json'lar:
  lang.json, projects.json  kod hajmi va o'zgargan loyihalar, haftada bir yangilanadi (yopiq repolar ham hisobda)
  week.json, year.json      qo'lda yoziladi; eskirgan hafta kartadan o'zi tushib qoladi
python3 tools/profile_card.py [--html contributions.html] [--out assets]
"""
import datetime, html as H, json, math, os, re, sys, textwrap, urllib.request
import banner

USER = 'burhoniddinoff'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONO = banner.MONO
THEMES = {
    'dark': dict(bg='#0d1117', panel='#161b22', border='#30363d', fg='#e6edf3', muted='#8b949e', accent='#58a6ff',
                 green='#3fb950', key='#ffa657', dots='#3d444d', levels=['#1b222b', '#443c86', '#7d58ad', '#cc6f9c', '#f7a981'], hero='#f7a981',
                 ascii=dict(m='#ffe9b8', k='#b39c74', h='#6f7fe8', i='#c3ccff', b='#4a58b8', r='#ff7b8b', c='#a78bfa', o='#ffb7a0', g='#5a4a8e', s='#8b949e')),
    'light': dict(bg='#ffffff', panel='#f6f8fa', border='#d0d7de', fg='#1f2328', muted='#59636e', accent='#0969da',
                  green='#1a7f37', key='#953800', dots='#c4ccd4', levels=['#e9edf1', '#c5bdf0', '#9a86dd', '#c868a6', '#e8637c'], hero='#c2255c',
                  ascii=dict(m='#e0a63a', k='#eed9a8', h='#1b2244', i='#5266c9', b='#3a4f98', r='#d6336c', c='#262c47', o='#f0637a', g='#5aa06f', s='#afb8c1')),
}
LANG_COLORS = {'Python': '#3572A5', 'JavaScript': '#e3c93b', 'HTML': '#e34c26', 'CSS': '#663399', 'PowerShell': '#5391FE',
               'C#': '#178600', 'Shell': '#89e051', 'TypeScript': '#3178c6', 'Kotlin': '#A97BFF', 'Java': '#b07219', 'Other': '#6e7681'}
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default


def load(name):
    return json.load(open(os.path.join(ROOT, 'assets', name + '.json'), encoding='utf-8'))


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


def when(s):
    return datetime.date.fromisoformat(s)


def short(d):
    return '%d %s' % (d.day, MONTHS[d.month - 1])


def period(a, b):
    """21–27 Dec yoki 28 Dec – 3 Jan"""
    return '%d–%s' % (a.day, short(b)) if a.month == b.month else '%s – %s' % (short(a), short(b))


def facts(days):
    """Kartadagi raqamlar. Eskirgan ma'lumot bu yerda tushib qoladi, rasmlar faqat borini chizadi."""
    today, vals = when(list(days)[-1]), [n for n, _ in days.values()]
    f = dict(today=today, total=sum(vals), active=sum(1 for v in vals if v), langs=shares(load('lang')), android=load('wakatime')['android_hours'], changed=None, block=None)
    p, w = load('projects'), load('week')
    if (today - when(p['date'])).days <= 21:
        f['changed'] = p['changed']
    a, b = when(w['from']), when(w['to'])
    ago = ((today - datetime.timedelta(days=today.weekday())) - (b - datetime.timedelta(days=b.weekday()))).days // 7  # to'liq haftalarda
    if ago in (0, 1) and w['items']:
        f['block'] = ('%s week, %s' % ('This' if ago == 0 else 'Last', period(a, b)), w['items'][:3])
    elif (today - when(p['date'])).days <= 60:  # yangi hafta hali yozilmagan: oxirgi o'zgargan loyihalar va sanasi
        f['block'] = ('Recently changed', [(n, short(when(d))) for n, d in p['recent'][:3]])
    return f


def shares(langs):
    """Tillar ulushi: XAML C# ga qo'shiladi, 5% dan kichiklari 'Other' ga yig'iladi."""
    langs = dict(langs)
    langs['C#'] = langs.get('C#', 0) + langs.pop('XAML', 0)
    tot = sum(langs.values()) or 1
    items = sorted(((k, v) for k, v in langs.items() if v / tot >= .05 and k != 'Other'), key=lambda kv: -kv[1])
    items.append(('Other', tot - sum(v for _, v in items)))
    foiz = {k: 100 * v / tot for k, v in items}
    butun = {k: int(x) for k, x in foiz.items()}
    for k in sorted(foiz, key=lambda k: butun[k] - foiz[k])[:100 - sum(butun.values())]:
        butun[k] += 1  # yaxlitlangan foizlar yig'indisi doim 100 bo'ladi
    return [(k, n / 100) for k, n in butun.items() if n]


def weeks(days, n):
    """So'nggi n hafta: [(hafta, kun 0=yakshanba, sana, soni, daraja)]"""
    last = when(list(days)[-1])
    d = last - datetime.timedelta(days=(last.weekday() + 1) % 7 + (n - 1) * 7)
    out = []
    while d <= last:
        c, lv = days.get(d.isoformat(), (0, 0))
        out.append((len(out) // 7, len(out) % 7, d, c, lv))
        d += datetime.timedelta(days=1)
    return out


def span(days, lo=13, hi=26):
    """Shahar necha hafta: tarix to'lgani sari 13 dan 26 gacha o'zi kengayadi, bo'sh yer qolmaydi."""
    ds = list(days)
    first = next((d for d in ds[-hi * 7:] if days[d][0]), ds[-1])
    return max(lo, min(hi, (when(ds[-1]) - when(first)).days // 7 + 1))


def fmt(n):
    return '{:,}'.format(n)


def esc(s):
    return H.escape(str(s))


def frame(t, w, h, label, title=None, css=''):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, w, h, H.escape(label, quote=True)),
         '<style>text{font-family:%s;fill:%s}.m{fill:%s}.a{fill:%s}.g{fill:%s}.k{fill:%s}.b{font-weight:600}%s</style>' % (MONO, t['fg'], t['muted'], t['accent'], t['green'], t['key'], css),
         '<rect x=".5" y=".5" width="%d" height="%d" rx="12" fill="%s" stroke="%s"/>' % (w - 1, h - 1, t['bg'], t['border'])]
    if title:
        o.append('<path d="M.5 12.5a12 12 0 0 1 12-12h%da12 12 0 0 1 12 12v22.5h-%dz" fill="%s"/><path d="M0 35h%d" stroke="%s"/>' % (w - 25, w - 1, t['panel'], w, t['border']))
        for k, c in enumerate(['#ff5f57', '#febc2e', '#28c840']):
            o.append('<circle cx="%d" cy="18" r="5.5" fill="%s"/>' % (22 + k * 18, c))
        o.append('<text x="%d" y="22.5" font-size="12" class="m" text-anchor="middle">%s</text>' % (w // 2, esc(title)))
    return o


# ---------- terminal karta ----------
CURSOR = '.cur{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}@media (prefers-reduced-motion:reduce){.cur{animation:none}}'


def ascii_art():
    """assets/ascii.json (oy, bola, mushuk): har katak rang guruhi -> [(belgi, guruh)]."""
    ramp = dict(m='::;:', k='.', h='@%#@', i='*', b='#%*#', r='O', c='@', o='+', g='=-', s='.*+')
    out = []
    for y, row in enumerate(load('ascii')):
        out.append([(' ' if c == ' ' else ramp[c][(x * 7 + y * 5) % len(ramp[c])], c) for x, c in enumerate(row)])
    return out


def card_label(f):
    s = 'Abdulqodir, Andijan, Uzbekistan. %s contributions in the last year, %d active days.' % (fmt(f['total']), f['active'])
    if f['changed']:
        s += ' %d projects changed in the last 30 days.' % f['changed']
    if f['block']:
        s += ' %s: %s.' % (f['block'][0], '; '.join('%s, %s' % tuple(x) for x in f['block'][1]))
    return s


def now(f):
    """Hozirgi asosiy tillar: o'lchovdan olinadi, belgilash tillari sanalmaydi."""
    return [k for k, _ in f['langs'] if k not in ('HTML', 'CSS', 'Other')]


def card(f, t):
    W, Hh = 900, 478
    o = frame(t, W, Hh, card_label(f), 'abdulqodir@andijan: ~', CURSOR)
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
        o.append('<text x="%d" y="%d" font-size="13" class="b">%s</text><path d="M%d %dH%d" stroke="%s"/>' % (X0, y, esc(s), X0 + len(s) * 8 + 8, y - 4, X1, t['dots']))
        y += 21.5

    def row(k, v, cls='', x0=X0, x1=X1, step=True):
        nonlocal y
        a, b = x0 + (len(k) + 1) * 7.9 + 5, x1 - len(v) * 7.9 - 6
        o.append('<text x="%d" y="%.1f" font-size="13"><tspan class="k">%s</tspan><tspan class="m">:</tspan></text>' % (x0, y, esc(k)))
        if b - a > 6:
            o.append('<path d="M%.1f %.1fH%.1f" stroke="%s" stroke-width="1.5" stroke-dasharray="1.5 6"/>' % (a, y - 3, b, t['dots']))
        o.append('<text x="%d" y="%.1f" font-size="13" text-anchor="end" class="%s">%s</text>' % (x1, y, cls, esc(v)))
        if step:
            y += 21
    head('abdulqodir@andijan')
    row('Location', 'Andijan, Uzbekistan')
    row('Coding since', '2022')
    y += 9
    row('Languages.Now', ', '.join(now(f) + ['PowerShell']))
    row('Languages.Before', 'Kotlin, Java')
    row('Android', '%s hours on WakaTime' % fmt(f['android']))
    y += 9
    row('Backend', 'FastAPI, aiogram, SQLite, Linux')
    row('Frontend', 'React, Telegram Mini Apps')
    row('Integrations', 'Google Sheets, Hikvision, 1C')
    if f['block']:
        y += 12
        head(f['block'][0])
        for k, v in f['block'][1]:
            row(k, v)
    y += 12
    head('GitHub, last 12 months')
    m = (X0 + X1) // 2
    row('Contributions', fmt(f['total']), 'b a', X0, m - 12, False)
    row('Active days', str(f['active']), 'b', m + 12, X1)
    if f['changed']:
        row('Projects changed, last 30 days', str(f['changed']), 'b g')
    o.append('<text x="26" y="%d" font-size="13"><tspan class="g">$</tspan> <tspan class="cur">▋</tspan></text>' % (Hh - 20))
    o.append('<text x="%d" y="%d" font-size="11" class="m" text-anchor="end">updated %s, private work included</text></svg>' % (X1, Hh - 14, '%s %d' % (short(f['today']), f['today'].year)))
    return '\n'.join(o) + '\n'


def card_phone(f, t):
    """400 birlik keng, matn 16 px: 308 px ekranda ham ~12 px bo'lib o'qiladi. ASCII rasm bu yerga sig'maydi."""
    W, y, body = 400, 66, []

    def head(s):
        nonlocal y
        y += 10 if body else 0
        body.append('<text x="22" y="%d" font-size="16" class="b">%s</text><path d="M%.0f %dH378" stroke="%s"/>' % (y, esc(s), 22 + len(s) * 9.8 + 8, y - 5, t['dots']))
        y += 29

    def row(k, v, cls='b'):
        nonlocal y
        body.append('<text x="22" y="%d" font-size="16" class="k">%s</text><text x="378" y="%d" font-size="16" text-anchor="end" class="%s">%s</text>' % (y, esc(k), y, cls, esc(v)))
        y += 27
    head('abdulqodir@andijan')
    for k, v in (('Location', 'Andijan, Uzbekistan'), ('Coding since', '2022'), ('Now', ', '.join(now(f)[:3])), ('Before', 'Kotlin, Java'),
                 ('Android', '%s hours' % fmt(f['android'])), ('Backend', 'FastAPI, aiogram'), ('Frontend', 'React, Mini Apps')):
        row(k, v)
    if f['block']:
        head(f['block'][0])
        for k, v in f['block'][1]:
            row(k, v)
    head('Last 12 months')
    row('Contributions', fmt(f['total']), 'b a')
    row('Active days', str(f['active']))
    if f['changed']:
        row('Projects, 30 days', str(f['changed']), 'b g')
    return '\n'.join(frame(t, W, y + 2, card_label(f), 'abdulqodir@andijan: ~') + body + ['</svg>']) + '\n'


# ---------- 3D shahar ----------
def shade(c, k):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    v = [round(x * k) if k <= 1 else round(x + (255 - x) * (k - 1)) for x in v]
    return '#%02x%02x%02x' % tuple(v)


def towers(cells, t, a, b, cx, cy, k, fs):
    """Bir kun bitta minora. a, b: katakning yarim eni va bo'yi, k: balandlik ko'paytmasi."""
    P = lambda w, d, z=0: '%.1f %.1f' % (cx + (w - d) * a, cy + (w + d) * b - z)
    g, o = .07, []
    for w, d, date, n, lv in sorted(cells, key=lambda c: (c[0] + c[1], c[0])):
        c = t['levels'][lv]
        h = 3 if n == 0 else 7 + k * math.log2(1 + n)
        w0, w1, d0, d1 = w + g, w + 1 - g, d + g, d + 1 - g
        o.append('<g><title>%s: %d</title><path d="M%sL%sL%sL%sZ" fill="%s"/><path d="M%sL%sL%sL%sZ" fill="%s"/><path d="M%sL%sL%sL%sZ" fill="%s"/></g>' % (
            date.isoformat(), n,
            P(w0, d1, h), P(w1, d1, h), P(w1, d1), P(w0, d1), shade(c, .78),
            P(w1, d1, h), P(w1, d0, h), P(w1, d0), P(w1, d1), shade(c, .58),
            P(w0, d0, h), P(w1, d0, h), P(w1, d1, h), P(w0, d1, h), shade(c, 1.12) if n else c))
    seen = None
    for w, d, date, n, lv in cells:
        if d == 6 and date.month != seen and (seen is not None or date.day < 20):
            o.append('<text x="%.1f" y="%.1f" font-size="%s" class="m" text-anchor="middle">%s</text>' % (cx + (w - 7) * a + 8, cy + (w + 7) * b + fs * 1.7, fs, MONTHS[date.month - 1]))
        if d == 6:
            seen = date.month
    return o


def bar(langs, x0, x1, y):
    o, x = ['<clipPath id="bar"><rect x="%d" y="%d" width="%d" height="9" rx="4.5"/></clipPath><g clip-path="url(#bar)">' % (x0, y, x1 - x0)], x0
    for name, v in langs:
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="9" fill="%s"/>' % (x, y, (x1 - x0) * v + .5, LANG_COLORS.get(name, '#6e7681')))
        x += (x1 - x0) * v
    return o + ['</g>']


def headline(f, days, n):
    """Shahar ustidagi katta raqam: o'zgargan loyihalar, u eskirgan bo'lsa faol kunlar."""
    if f['changed']:
        return 'projects changed, last 30 days', f['changed']
    return 'active days, last %d weeks' % n, sum(1 for c in weeks(days, n) if c[3])


def city_label(f, n):
    return '3D view of the last %d weeks of GitHub contributions, one tower per day. Languages in my projects: %s.' % (n, ', '.join('%s %.0f%%' % (k, 100 * v) for k, v in f['langs']))


def city(f, days, t):
    W, Hh, n = 900, 474, span(days)
    a = min(33, 690 / (n + 7))
    o = frame(t, W, Hh, city_label(f, n)) + towers(weeks(days, n), t, a, a * .436, 26 + 7 * a, 96, 11.5 + 2 * (26 - n) / 13, 13)
    text, num = headline(f, days, n)
    o.append('<text x="872" y="50" font-size="13" class="m" text-anchor="end">%s</text><text x="872" y="92" font-size="40" class="b" style="fill:%s" text-anchor="end">%s</text>'
             '<text x="872" y="118" font-size="13" class="m" text-anchor="end">last %d weeks, one tower per day</text>' % (text, t['hero'], num, n))
    o.append('<path d="M26 400H874" stroke="%s"/>' % t['border'])
    x = 26
    for name, v in f['langs']:
        s = '%s %.0f%%' % (name, 100 * v)
        o.append('<circle cx="%.1f" cy="423" r="4.5" fill="%s"/><text x="%.1f" y="427.5" font-size="13">%s</text>' % (x + 4.5, LANG_COLORS.get(name, '#6e7681'), x + 15, esc(s)))
        x += 15 + len(s) * 7.9 + 22
    o.append('<text x="874" y="427.5" font-size="13" class="m" text-anchor="end">languages in my projects</text>')
    return '\n'.join(o + bar(f['langs'], 26, 874, 438) + ['</svg>']) + '\n'


def city_phone(f, days, t):
    n = 13
    text, num = headline(f, days, n)
    o = frame(t, 400, 412, city_label(f, n))
    o.append('<text x="22" y="40" font-size="16" class="m">%s</text><text x="22" y="82" font-size="40" class="b" style="fill:%s">%s</text>'
             '<text x="378" y="68" font-size="14" class="m" text-anchor="end">last %d weeks,</text><text x="378" y="87" font-size="14" class="m" text-anchor="end">one tower per day</text>' % (text, t['hero'], num, n))
    o += towers(weeks(days, n), t, 17.4, 7.7, 140, 118, 7.4, 14)
    o.append('<path d="M22 318H378" stroke="%s"/>' % t['border'])
    o += bar(f['langs'], 22, 378, 334)
    for i, (name, v) in enumerate(f['langs'][:4]):
        x, y = 22 + i % 2 * 186, 366 + i // 2 * 24
        o.append('<circle cx="%d" cy="%d" r="5" fill="%s"/><text x="%d" y="%d" font-size="16">%s %.0f%%</text>' % (x + 5, y - 5, LANG_COLORS.get(name, '#6e7681'), x + 17, y, esc(name), 100 * v))
    return '\n'.join(o + ['</svg>']) + '\n'


# ---------- yil ----------
FULL = dict(zip(MONTHS, 'January February March April May June July August September October November December'.split()))


def year_data():
    """Faqat yozilgan oylar: [(oy, [(nom, izoh)])]"""
    y = load('year')
    ms = [(m, [tuple(x) for x in y['months'][m]]) for m in MONTHS if y['months'].get(m)]
    label = '%d, %s to %s. %s' % (y['year'], FULL[ms[0][0]], FULL[ms[-1][0]], ' '.join('%s: %s.' % (FULL[m], '; '.join('%s, %s' % x for x in q)) for m, q in ms))
    return y['year'], ms, label


def gradient(t):
    return '<defs><linearGradient id="yg" x1="0" x2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % (t['levels'][2], t['hero'])


def mark(t, i, n):
    """Oy rangi: yil boshidan oxiriga qarab isiydi."""
    return t['levels'][1 + min(3, round(3 * i / max(1, n - 1)))]


def entry(q, x, y, chars, fs, t):
    """Oydagi ishlar: nomi qalin, izohi ostida. Qaytaradi: (svg, oxirgi y)"""
    o, step = [], fs * 1.5
    for name, text in q:
        o.append('<text x="%.1f" y="%.1f" font-size="%s" class="b">%s</text>' % (x, y, fs, esc(name)))
        for line in textwrap.wrap(text, chars):
            y += step
            o.append('<text x="%.1f" y="%.1f" font-size="%s" class="m">%s</text>' % (x, y, fs, esc(line)))
        y += step + 8
    return o, y - step - 8


def year(t):
    y0, ms, label = year_data()
    W, gap, n = 900, 14, len(ms)
    per = n if n <= 5 else (n + 1) // 2
    cw = (W - 56 - gap * (per - 1)) / per
    chars, top, body = int((cw - 26) / 7.9), 146, []
    for r in range(0, n, per):
        line, low = ms[r:r + per], 0
        cells = [entry(q, 28 + i * (cw + gap) + 13, top + 48, chars, 13, t) for i, (m, q) in enumerate(line)]
        low = max(y for _, y in cells) + 18
        body.append('<path d="M28 %dH872" stroke="%s" stroke-width="2"/>' % (top, t['dots']))
        for i, (m, q) in enumerate(line):
            x, c = 28 + i * (cw + gap), mark(t, r + i, n)
            body.append('<circle cx="%.1f" cy="%d" r="7" fill="%s" stroke="%s" stroke-width="3"/><text x="%.1f" y="%d" font-size="14" class="b">%s</text>' % (x + 8, top, c, t['bg'], x + 1, top - 16, m))
            body.append('<rect x="%.1f" y="%d" width="%.1f" height="%.1f" rx="10" fill="%s"/><rect x="%.1f" y="%d" width="%.1f" height="4" rx="2" fill="%s"/>' % (x, top + 20, cw, low - top - 20, t['panel'], x, top + 20, cw, c))
            body += cells[i][0]
        top = low + 50
    Hh = int(top - 50 + 26)
    o = frame(t, W, Hh, label) + [gradient(t), '<text x="24" y="88" font-size="72" style="fill:url(#yg);font-weight:800">%d</text>' % y0,
        '<text x="872" y="58" font-size="14" text-anchor="end">what I built, month by month</text><text x="872" y="82" font-size="13" class="m" text-anchor="end">%s to %s</text>' % (FULL[ms[0][0]], FULL[ms[-1][0]])]
    return '\n'.join(o + body + ['</svg>']) + '\n'


def year_phone(t):
    y0, ms, label = year_data()
    y, body, dots = 132, [], []
    for i, (m, q) in enumerate(ms):
        dots.append('<circle cx="30" cy="%.1f" r="7" fill="%s" stroke="%s" stroke-width="3"/>' % (y - 5, mark(t, i, len(ms)), t['bg']))
        body.append('<text x="48" y="%.1f" font-size="16" class="b">%s</text>' % (y, m))
        o, y = entry(q, 100, y, 28, 16, t)
        body += o
        y += 40
    Hh = int(y - 40 + 26)
    o = frame(t, 400, Hh, label) + [gradient(t), '<text x="18" y="78" font-size="60" style="fill:url(#yg);font-weight:800">%d</text>' % y0,
        '<text x="378" y="50" font-size="14" text-anchor="end">month by month</text><text x="378" y="72" font-size="14" class="m" text-anchor="end">%s to %s</text>' % (ms[0][0], ms[-1][0]),
        '<path d="M30 127V%.1f" stroke="%s" stroke-width="2"/>' % (Hh - 24, t['dots'])]
    return '\n'.join(o + dots + body + ['</svg>']) + '\n'


def main():
    days = calendar(arg('--html'))
    f = facts(days)
    out = arg('--out', os.path.join(ROOT, 'assets'))
    os.makedirs(out, exist_ok=True)
    for name, t in THEMES.items():
        for part, svg in (('banner', banner.banner(name, f['today'])), ('banner-phone', banner.banner_phone(name, f['today'])), ('card', card(f, t)), ('card-phone', card_phone(f, t)), ('city', city(f, days, t)),
                          ('city-phone', city_phone(f, days, t)), ('year', year(t)), ('year-phone', year_phone(t))):
            with open(os.path.join(out, '%s-%s.svg' % (part, name)), 'w', encoding='utf-8', newline='\n') as q:
                q.write(svg)
    print(json.dumps(f, default=str, ensure_ascii=False))


if __name__ == '__main__':
    main()
