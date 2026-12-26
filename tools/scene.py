"""Banner manzarasi: tungi (qora mavzu) va kunduzgi (yorug' mavzu) shahar ustida o'tirgan bola va mushuk.
Ikki fasl: bahorda olcha gulbarglari, qishda qor, qorli tomlar, simlarda chiroqlar va sharf."""
import math, random

W, H = 900, 300
PAL = {
    'dark': dict(sky=[(0, '#0a0f24'), (.34, '#1a2150'), (.62, '#4a3f86'), (.82, '#b2658f'), (1, '#f0a07c')],
                 orb='#fff3d6', glow='#ffd9a8', gop=.55, star='#ffffff', cloud=('#5a4a8e', '#8f6aa6', '#f2a7a8'), cop=.9,
                 far='#4b3c78', mid='#2a2553', city='#171a3a', win=['#ffd98a', '#ffb86b', '#9fd8ff'], rail='#10132b', train='#d9dcf0', tshade='#8d8fc0', tline='#ff7b8b', twin='#ffe7a3',
                 ground='#0a0d1f', grass='#141a36', pole='#0d1026', wire='#0d1026', hood='#232b57', hood2='#171d40', hair='#0f1330', hairhi='#3a478f', rim='#ffb7a0',
                 phone='#ff7b8b', cat='#0d1026', petal=['#ffc2d6', '#ff9fc0', '#ffd9e4'], skin='#c98f86', fg='#ffffff', sub='#c9d1f5', accent='#ffb7c9', border='#30363d'),
    'light': dict(sky=[(0, '#6fb9f2'), (.45, '#a9d8fb'), (.8, '#dff2ff'), (1, '#fff3e2')],
                  orb='#ffffff', glow='#fff6d8', gop=.9, star=None, cloud=('#c3dcf3', '#e6f2fc', '#ffffff'), cop=1,
                  far='#a9c8e6', mid='#86abd3', city='#6288b8', win=['#d8ebfb', '#eef8ff', '#c2ddf5'], rail='#4a6c9b', train='#ffffff', tshade='#c7d6e8', tline='#f0637a', twin='#5d86b5',
                  ground='#3f7d58', grass='#5aa06f', pole='#41587c', wire='#41587c', hood='#33477f', hood2='#26376a', hair='#1b2244', hairhi='#5266ad', rim='#ffffff',
                  phone='#f0637a', cat='#262c47', petal=['#ff9fc0', '#ffb8d0', '#f77fa8'], skin='#f3c6b0', fg='#0c2340', sub='#1f466e', accent='#c2255c', border='#d0d7de'),
}
# Qishda o'zgaradigan ranglar; `snow` bor bo'lsa manzara qishki chiziladi
WINTER = {
    'dark': dict(grass='#7f8bc9', ground='#d7dffb', far='#5a4f93', snow='#e8edff', shade='#aab6ea', flake=''),
    'light': dict(grass='#d3e6f7', ground='#ffffff', far='#cfe2f3', cloud=('#cfe0f0', '#e8f2fb', '#ffffff'), snow='#ffffff', shade='#dbe9f6', flake=' stroke="#9fc3e6" stroke-width=".5"'),
}
LIGHTS = ['#ffd166', '#ff7b8b', '#8fd3ff', '#9be7a8']


def cloud(rnd, cx, base, w, h, c, idn, op=1.0):
    """To'p-to'p bulut: soya, asosiy rang va yorug' chekka bitta qolipda."""
    pts = []
    n = max(9, int(w / 13))
    for i in range(n):
        u = (i + .5) / n * 2 - 1
        env = (1 - abs(u) ** 1.7) * (.72 + .28 * math.sin(u * 5 + cx))
        r = (10 + 20 * rnd.random()) * (h / 60) * (.45 + .6 * env)
        pts.append((cx + u * w / 2, base - h * env * .62 - r * .15, r + 4))
        pts.append((cx + u * w / 2 + rnd.uniform(-6, 6), base - h * env * .25, r * .95 + 4))
    circ = lambda dx, dy, k: ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (x + dx, y + dy, r * k) for x, y, r in pts)
    return ('<clipPath id="%s">%s</clipPath><g clip-path="url(#%s)" opacity="%s"><g clip-path="url(#%sb)"><g fill="%s">%s</g><g fill="%s">%s</g><g fill="%s">%s</g></g></g>'
            '<clipPath id="%sb"><rect x="0" y="0" width="%d" height="%.1f"/></clipPath>') % (
        idn, circ(0, 0, 1), idn, op, idn, c[2], circ(0, 0, 1), c[1], circ(-2.5, 4.5, .97), c[0], circ(-5, 13, .93), idn, W, base)


def skyline(rnd, x0, x1, base, hmin, hmax, fill, win=None, wop=1, flick=False, snow=None, sop=1):
    o, x, wins, caps = [], x0, [], ''
    while x < x1:
        w = rnd.choice([14, 18, 22, 26, 32])
        h = rnd.uniform(hmin, hmax)
        y = base - h
        o.append('M%.0f %.0fV%.1fH%.0fV%.0fZ' % (x, H, y, x + w, H))
        caps += 'M%.0f %.1fh%.0fv2.6q-%.1f 1.6-%.0f 0z' % (x, y - 1, w, w / 2, w)
        k = rnd.random()
        if k < .22:
            o.append('M%.0f %.1fv-11h1.4v11z' % (x + w * .45, y))
        elif k < .42:
            o.append('M%.0f %.1fv-5h%.0fv5z' % (x + 4, y, w - 9))
        if win:
            for wy in range(int(y) + 6, H, 8):
                for wx in range(int(x) + 4, int(x + w) - 4, 6):
                    if rnd.random() < .34:
                        wins.append((wx, wy, rnd.choice(win)))
        x += w + rnd.choice([0, 0, 1, 3])
    s = '<path d="%s" fill="%s"/>' % (''.join(o), fill)
    for c in (win or []):
        d = ''.join('M%d %dh2.6v3.4h-2.6z' % (a, b) for a, b, q in wins if q == c)
        s += '<path d="%s" fill="%s" opacity="%s"/>' % (d, c, wop)
    if flick:
        for a, b, q in rnd.sample(wins, min(7, len(wins))):
            s += '<path d="M%d %dh2.6v3.4h-2.6z" fill="%s"><animate attributeName="opacity" dur="%ds" repeatCount="indefinite" calcMode="discrete" keyTimes="0;.5;1" values="0;1;1"/></path>' % (a, b, win[0], rnd.randint(6, 14))
    if snow:
        s += '<path d="%s" fill="%s" opacity="%s"/>' % (caps, snow, sop)
    return s


# ---- odam va mushuk: (0,0) o'tirgan joyning o'rtasi, yuqori = minus ----
HAIR = ('M-8-42Q-14-42-15-46Q-13-46-12.5-48Q-17-49-18.5-53Q-15-53-14-55Q-18-58-18-64Q-14-62-12.5-63Q-14-69-11-74Q-8-70-6-70Q-4-76 2-78Q2-73 4-72'
        'Q9-76 14-74Q11-70 12-67Q17-67 19-62Q15-61 14.5-58Q18-56 19-51Q15-52 13.5-49Q15-46 15-42Q12-44 9-42Q7-38 3-37Q3-40 1-41Q-2-37-6-37Q-5-40-8-42Z')
BODY = 'M-20 0C-22-13-22-27-15-34C-9-39 9-39 15-34C22-27 22-13 20 0Z'
ARMS = 'M-13-35C-24-32-29-17-33-1L-26 0C-23-10-20-17-15-22ZM13-35C24-32 29-17 33-1L26 0C23-10 20-17 15-22Z'
HOOD = 'M-15-34C-16-43-8-46 0-46C8-46 16-43 15-34C10-27-10-27-15-34Z'
CAT = 'M-9.5 0C-12-8-8-15-5-18C-8-21-8.5-26-7.5-32L-3.5-28.5Q0-29.5 3.5-28.5L7.5-32C8.5-26 8-21 5-18C8-15 12-8 9.5 0Z'


def person(p, x, y, s):
    shape = '<path d="%s"/><path d="%s"/><path d="%s"/><path d="%s"/>' % (BODY, ARMS, HOOD, HAIR)
    return ('<g transform="translate(%s %s) scale(%s)"><g fill="%s" transform="translate(1.1 -.8)">%s</g><path d="%s" fill="%s"/><path d="%s" fill="%s"/><path d="M0-27V0" stroke="%s" stroke-width=".7"/>'
            '<path d="M-10-3Q0 1 10-3" fill="none" stroke="%s" stroke-width=".8"/>'
            '<path d="M-3-37h6v-6h-6z" fill="%s"/><path d="%s" fill="%s"/><path d="M-11-34.5C-7-30 7-30 11-34.5C8-38-8-38-11-34.5Z" fill="%s"/><path d="%s" fill="%s"/>'
            '<path d="M-8-66Q-3-71 3-69M-10-60Q-4-65 0-65M5-65Q10-65 12-60" fill="none" stroke="%s" stroke-width="1.3" stroke-linecap="round"/>'
            '<path d="M-14.5-55C-15-75 15-75 14.5-55" fill="none" stroke="%s" stroke-width="2.2"/><rect x="-17.5" y="-59" width="5" height="11" rx="2.5" fill="%s"/><rect x="12.5" y="-59" width="5" height="11" rx="2.5" fill="%s"/></g>') % (
        x, y, s, p['rim'], shape, ARMS, p['hood2'], BODY, p['hood'], p['hood2'], p['hood2'], p['skin'], HOOD, p['hood'], p['hood2'], HAIR, p['hair'], p['hairhi'], p['phone'], p['phone'], p['phone'])


def scarf(x, y, s):
    return ('<g transform="translate(%s %s) scale(%s)"><path d="M7-31L13-14L18.5-16.5L12-33Z" fill="#c92a3a"/><path d="M-14.5-37C-9-31 9-31 14.5-37L15.5-32C9-26-9-26-15.5-32Z" fill="#e5484d"/>'
            '<path d="M10-22.5l5.2-2.3M11.7-18l5.3-2.3" stroke="#fff" stroke-width="1.3"/></g>') % (x, y, s)


def cat(p, x, y, s):
    t = ['M8-2C16-1 21-5 20-12C19.5-16 23-17 24-14', 'M8-2C16 0 23-3 23-10C23-15 19-17 18-14', 'M8-2C16-1 21-5 20-12C19.5-16 23-17 24-14']
    tail = '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"><animate attributeName="d" dur="3.6s" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" keyTimes="0;.5;1" values="%s"/></path>'
    return ('<g transform="translate(%s %s) scale(%s)"><g transform="translate(1 -.7)"><path d="%s" fill="%s"/>%s</g>%s<path d="%s" fill="%s"/><path d="M-4.5-18.5Q0-16 4.5-18.5" fill="none" stroke="%s" stroke-width="1.6"/></g>') % (
        x, y, s, CAT, p['rim'], tail % (t[0], p['rim'], 3.4, ';'.join(t)), tail % (t[0], p['cat'], 3.4, ';'.join(t)), CAT, p['cat'], p['phone'])


def pole(p, x, y0, y1, s):
    return '<g fill="%s"><path d="M%.1f %.1fL%.1f %.1fh%.1fL%.1f %.1fz"/>%s<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/></g>' % (
        p['pole'], x - 2.4 * s, y1, x - 1.6 * s, y0, 3.2 * s, x + 2.4 * s, y1,
        ''.join('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>%s' % (x - w * s, y0 + dy * s, 2 * w * s, 2.2 * s, ''.join(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (x + k * w * s - 1 * s, y0 + (dy - 4) * s, 2 * s, 4 * s) for k in (-.92, -.45, .45, .92))) for w, dy in ((19, 8), (15, 22))),
        x + 3 * s, y0 + 32 * s, 8 * s, 15 * s, 2 * s) + (
        '<path d="M%.1f %.1fh%.1fv-1.6q-%.1f-2.4-%.1f 0z" fill="%s"/>' % (x - 19 * s, y0 + 8 * s, 38 * s, 19 * s, 38 * s, p['snow']) if 'snow' in p else '')


def wires(p, a, b):
    (x0, y0, s0), (x1, y1, s1) = a, b
    d = ''
    for w, dy in ((19, 8), (15, 22)):
        for k in (-.92, .45, .92):
            xa, ya, xb, yb = x0 + k * w * s0, y0 + (dy - 4) * s0, x1 + k * w * s1, y1 + (dy - 4) * s1
            d += 'M%.1f %.1fQ%.1f %.1f %.1f %.1f' % (xa, ya, (xa + xb) / 2, (ya + yb) / 2 + 20 * (s0 + s1) / 2, xb, yb)
    s = '<path d="%s" fill="none" stroke="%s" stroke-width=".9" opacity=".75"/>' % (d, p['wire'])
    if 'snow' in p:  # eng pastki simda yonib-o'chadigan chiroqlar
        rnd, n, cx, cy = random.Random(int(x0)), max(5, int(abs(xb - xa) / 17)), (xa + xb) / 2, (ya + yb) / 2 + 20 * (s0 + s1) / 2
        for i in range(1, n):
            t = i / n
            x, y = (1 - t) ** 2 * xa + 2 * t * (1 - t) * cx + t * t * xb, (1 - t) ** 2 * ya + 2 * t * (1 - t) * cy + t * t * yb
            r, c = 1.3 + 1.5 * (s0 * (1 - t) + s1 * t), LIGHTS[i % 4]
            s += ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".28"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"><animate attributeName="opacity" dur="%.1fs" begin="-%.1fs" repeatCount="indefinite" values="1;.35;1"/></circle>'
                  % (x, y + r, r * 2.3, c, x, y + r, r, c, rnd.uniform(1.8, 3.4), rnd.uniform(0, 3)))
    return s


def train(p, y):
    cars = ''
    for i in range(5):
        x = i * 78
        front = i == 4
        cars += '<path d="M%d %dv-17%sz" fill="%s"/>' % (x, y, 'h60q12 1 15 11l1 6' if front else 'h76v17', p['train'])
        cars += '<path d="M%d %dh%dv4h-%dz" fill="%s"/><path d="M%d %dh%dv1.8h-%dz" fill="%s"/>' % (x, y - 4, 76, 76, p['tshade'], x, y - 6.6 // 1, 76, 76, p['tline'])
        cars += ''.join('<rect x="%d" y="%d" width="8" height="6" rx="1" fill="%s"/>' % (x + 5 + k * 11, y - 14, p['twin']) for k in range(6 if not front else 5))
    return '<g>%s<animateTransform attributeName="transform" type="translate" dur="22s" repeatCount="indefinite" keyTimes="0;.7;1" values="-400 0;920 0;920 0"/></g>' % cars


def petals(p, rnd, n=16):
    o = []
    for i in range(n):
        x0, dur, amp, s = rnd.uniform(120, 1050), rnd.uniform(9, 17), rnd.uniform(14, 34), rnd.uniform(.7, 1.35)
        drift = rnd.uniform(190, 330)
        pts = 'M%.0f -14' % x0
        for k in range(1, 5):
            y = -14 + k * (H + 30) / 4
            x = x0 - drift * k / 4
            pts += 'Q%.0f %.0f %.0f %.0f' % (x + drift / 8 + amp * (1 if k % 2 else -1), y - (H + 30) / 8, x, y)
        o.append('<g opacity=".95"><path d="M0-4.5C3.5-3 3.5 2 0 4.5C-3.5 2-3.5-3 0-4.5Z" fill="%s" transform="scale(%.2f)"><animateTransform attributeName="transform" type="rotate" additive="sum" dur="%.1fs" repeatCount="indefinite" from="0" to="%d"/></path>'
                 '<animateMotion dur="%.1fs" begin="-%.1fs" repeatCount="indefinite" path="%s"/></g>' % (rnd.choice(p['petal']), s, rnd.uniform(3, 6), rnd.choice([360, -360]), dur, rnd.uniform(0, dur), pts))
    return ''.join(o)


def snowfall(p, rnd, n=70):
    o = []
    for i in range(n):
        x0, dur, s = rnd.uniform(-20, W + 120), rnd.uniform(9, 20), rnd.choice([.9, 1.1, 1.4, 1.8, 2.4])
        dx, amp, pts = rnd.uniform(20, 90), rnd.uniform(6, 16), 'M%.0f -8' % x0
        for k in range(1, 5):
            y, x = -8 + k * (H + 16) / 4, x0 - dx * k / 4
            pts += 'Q%.0f %.0f %.0f %.0f' % (x + dx / 8 + amp * (1 if k % 2 else -1), y - (H + 16) / 8, x, y)
        o.append('<circle r="%.1f" fill="#fff" opacity="%.2f"%s><animateMotion dur="%.1fs" begin="-%.1fs" repeatCount="indefinite" path="%s"/></circle>' % (
            s, rnd.uniform(.55, 1), p['flake'], dur * (2.6 / (s + 1)), rnd.uniform(0, dur), pts))
    return ''.join(o)


def scene(name, winter=False):
    p, rnd = dict(PAL[name], **(WINTER[name] if winter else {})), random.Random(11)
    dark = name == 'dark'
    ox, oy, orad = 690, 122, 66
    defs = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">%s</linearGradient>'
            '<radialGradient id="gl"><stop offset=".3" stop-color="%s" stop-opacity="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="tr" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>') % (
        ''.join('<stop offset="%s" stop-color="%s"/>' % (o * .92, c) for o, c in p['sky']), p['glow'], p['gop'], p['glow'])
    o = ['<rect width="%d" height="%d" fill="url(#sky)"/>' % (W, H)]
    if dark:
        st = ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" opacity="%.2f"/>' % (rnd.uniform(0, W), rnd.uniform(0, 1) ** 1.5 * 175, rnd.choice([.6, .7, .9, 1.2]), rnd.uniform(.35, 1)) for _ in range(120))
        o.append('<g fill="#fff">%s</g>' % st)
        for _ in range(14):
            o.append('<circle cx="%.1f" cy="%.1f" r="1.5" fill="#fff"><animate attributeName="opacity" dur="%.1fs" begin="-%.1fs" repeatCount="indefinite" values="1;.15;1"/></circle>' % (
                rnd.uniform(0, W), rnd.uniform(6, 130), rnd.uniform(2, 5), rnd.uniform(0, 4)))
        o.append('<g opacity="0" transform="rotate(158 520 20)"><rect x="520" y="20" width="110" height="1.6" fill="url(#tr)"/><animate attributeName="opacity" dur="9s" repeatCount="indefinite" keyTimes="0;.02;.07;.1;1" values="0;1;1;0;0"/>'
                 '<animateTransform attributeName="transform" type="translate" additive="sum" dur="9s" repeatCount="indefinite" keyTimes="0;.1;1" values="0 0;230 0;230 0"/></g>')
    o.append('<circle cx="%d" cy="%d" r="%d" fill="url(#gl)"/>' % (ox, oy, orad * 2.3))
    o.append('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (ox, oy, orad, p['orb']))
    if dark:
        o.append('<g fill="#e9cfae" opacity=".45"><circle cx="668" cy="98" r="13"/><circle cx="712" cy="86" r="7"/><circle cx="650" cy="126" r="6"/><circle cx="728" cy="112" r="10"/><circle cx="690" cy="72" r="4"/></g>')
    r2 = random.Random(4)
    o.append(cloud(r2, 470, 226, 330, 74, p['cloud'], 'c1', p['cop']))
    o.append(cloud(r2, 860, 226, 260, 96, p['cloud'], 'c2', p['cop']))
    o.append(cloud(r2, 120, 232, 300, 40, p['cloud'], 'c3', p['cop']))
    o.append('<path d="M0 232C60 214 110 226 170 210C230 196 270 218 330 214C400 206 440 190 500 206C560 220 620 208 680 214C760 222 820 204 900 212V300H0Z" fill="%s"/>' % p['far'])
    o.append(skyline(random.Random(5), -4, 900, 250, 6, 36, p['mid'], p['win'][:1], .35 if dark else .5, snow=p.get('snow'), sop=.55))
    o.append('<g>%s</g>' % train(p, 257))
    o.append('<path d="M0 257H900V261H0Z" fill="%s"/><path d="%s" fill="%s"/>' % (p['rail'], ''.join('M%d 261h5v39h-5z' % x for x in range(18, 900, 58)), p['rail']))
    o.append(skyline(random.Random(8), -6, 640, 296, 4, 27, p['city'], p['win'], .95, dark, p.get('snow'), .92))
    A, B, C = (838, 38, 1.35), (566, 132, .62), (452, 178, .34)
    o += [wires(p, A, B), wires(p, B, C), wires(p, (1010, -30, 1.9), A), pole(p, C[0], C[1], 262, C[2]), pole(p, B[0], B[1], 290, B[2])]
    o.append('<path d="M500 300C560 286 590 262 650 250C720 238 800 236 900 226V300Z" fill="%s"/>' % p['grass'])
    o.append(pole(p, A[0], A[1], 262, A[2]))
    o.append(person(p, 690, 249, 1.5) + (scarf(690, 249, 1.5) if winter else '') + cat(p, 758, 246, 1.35))
    o.append('<path d="M480 300C560 292 600 268 655 256C730 243 810 246 900 236V300Z" fill="%s"/>' % p['ground'])
    if winter:  # o't-o'lan o'rniga silliq qor uyumi
        o.append('<path d="M480 300C560 292 600 268 655 256C730 243 810 246 900 236" fill="none" stroke="%s" stroke-width="2.4" opacity=".95"/><path d="M560 300C640 286 700 268 790 268C840 268 870 262 900 258V300Z" fill="%s" opacity=".55"/>' % (p['snow'], p['shade']))
        o.append(snowfall(p, random.Random(21)))
        return defs, ''.join(o), p
    r3, g = random.Random(3), ''
    for i in range(110):
        x = 560 + i * 3.2 + r3.uniform(-1, 1)
        y = 292 - 40 * min(1, max(0, x - 560) / 110) ** .8 - (x - 670) * .055 * (x > 670)
        h, b = r3.uniform(4, 12), r3.uniform(-4, 4)
        g += 'M%.1f %.1fq%.1f-%.1f %.1f-%.1fq-%.1f %.1f 1 %.1fz' % (x, y + 4, b * .2, h * .6, b, h, b * .3, h * .5, h)
    o.append('<path d="%s" fill="%s"/>' % (g, p['ground']))
    o.append(petals(p, random.Random(21)))
    return defs, ''.join(o), p
