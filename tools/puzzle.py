"""Chess puzzle of the day: draws the board as an SVG and writes the text block in the README. Standard library only.

  python tools/puzzle.py [YYYY-MM-DD]

Puzzles come from the lichess open database (CC0). The pieces are drawn here, no image files are used.
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = {2: 'two', 3: 'three', 4: 'four'}
THEMES = {
    'dark': dict(a='#9d94cf', b='#574c92', hl='#f7a981', edge='#30363d', w='#fff6ec', wl='#231b47', k='#1d1640', kl='#d9d0ff', wt='#3b2f73', kt='#efe9ff'),
    'light': dict(a='#f1ecff', b='#a99ae0', hl='#f39a7a', edge='#d0d7de', w='#ffffff', wl='#2c2257', k='#2f2563', kl='#f3eeff', wt='#6f61a8', kt='#4a3f86'),
}
BASE = 'M27 79h46q4 0 4 4v5q0 3-3 3H26q-3 0-3-3v-5q0-4 4-4z'
PIECES = {  # 100 x 100 box; the first path is the silhouette, the second one the inner lines
    'p': ('M50 21a14.500 14.500 0 0 1 9.500 25.400c5 1.300 5.500 5.600 1.500 7.100C62 63 66 72 71 79H29c5-7 9-16 10-25.500-4-1.500-3.500-5.800 1.500-7.100A14.500 14.500 0 0 1 50 21z', ''),
    'r': ('M26 18h11v8h8v-8h10v8h8v-8h11v20l-8 7 3 27 6 7H25l6-7 3-27-8-7z', 'M35 45h30M32 72h36'),
    'n': ('M31 79c0-15 7-22 14-29-7 3-12 6-16 9l-9-8c3-9 9-20 17-27l-1-11 11 7c21 1 32 21 31 59z', 'M54 27c11 5 16 21 16 43'),
    'b': ('M50 9a6 6 0 0 1 4 10.500c10 6 19 17 19 29 0 9-4 14-9 17 1 5 4 10 8 13.500H28c4-3.500 7-8.500 8-13.500-5-3-9-8-9-17 0-12 9-23 19-29A6 6 0 0 1 50 9z', 'M57 28L47 43M36 65.500h28'),
    'q': ('M50 11a6 6 0 0 1 3 11.200L61 45l12-19a6 6 0 1 1 6 1.500L71 67l4 12H25l4-12-8-39.500a6 6 0 1 1 6-1.500l12 19 8-22.800A6 6 0 0 1 50 11z', 'M30 66h40'),
    'k': ('M46 6h8v7h7v8h-7v8c3 1.500 5 4 5 7 10-6 23-1 22 12-1 8-7 13-10 19l3 12H26l3-12c-3-6-9-11-10-19-1-13 12-18 22-12 0-3 2-5.500 5-7v-8h-7v-8h7z', 'M50 37v28M30 66h40'),
}


def pick(day):
    items = json.load(open(os.path.join(ROOT, 'tools', 'puzzles.json'), encoding='utf-8'))
    return items[day.toordinal() % len(items)]


def board(p, t):
    """The side to move is at the bottom; the move just played slides in once."""
    flip = p['fen'].split()[1] == 'b'

    def at(sq):
        f, r = 'abcdefgh'.index(sq[0]), int(sq[1]) - 1
        return ((7 - f) if flip else f) * 50, (r if flip else 7 - r) * 50
    side = 'Black' if flip else 'White'
    x0, y0 = at(p['last'][:2])
    x1, y1 = at(p['last'][2:4])
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400" role="img" aria-label="Chess puzzle: %s to move, mate in %s.">' % (side, WORDS[p['n']]),
         '<style>.w path{fill:%(w)s;stroke:%(wl)s}.w .i{stroke:%(wt)s}.k path{fill:%(k)s;stroke:%(kl)s}.k .i{stroke:%(kt)s}path{stroke-width:3.400;stroke-linejoin:round}.i{fill:none!important;stroke-width:3;stroke-linecap:round}' % t,
         '.m{animation:m .7s .5s cubic-bezier(.3,.1,.2,1) backwards}@keyframes m{from{transform:translate(%dpx,%dpx)}}@media (prefers-reduced-motion:reduce){.m{animation:none}}</style>' % (x0 - x1, y0 - y1),
         '<clipPath id="c"><rect width="400" height="400" rx="10"/></clipPath><g clip-path="url(#c)"><rect width="400" height="400" fill="%s"/><path d="%s" fill="%s" stroke="none"/>' % (
             t['a'], ''.join('M%d %dh50v50h-50z' % (x * 50, y * 50) for y in range(8) for x in range(8) if (x + y) % 2), t['b'])]
    for x, y in ((x0, y0), (x1, y1)):
        o.append('<rect x="%d" y="%d" width="50" height="50" fill="%s" opacity=".62"/>' % (x, y, t['hl']))
    late = ''
    for r, row in enumerate(p['fen'].split()[0].split('/')):
        f = 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
                continue
            sq = 'abcdefgh'[f] + str(8 - r)
            x, y = at(sq)
            a, i = PIECES[ch.lower()]
            g = '<g transform="translate(%.1f %.1f) scale(.49)" class="%s"><path d="%s"/><path d="%s"/>%s</g>' % (x + .5, y - .5, 'w' if ch.isupper() else 'k', a, BASE, '<path class="i" d="%s"/>' % i if i else '')
            if sq == p['last'][2:4]:
                late = '<g class="m">%s</g>' % g
            else:
                o.append(g)
            f += 1
    return ''.join(o) + late + '</g><rect x=".5" y=".5" width="399" height="399" rx="10" fill="none" stroke="%s"/></svg>\n' % t['edge']


def text(p):
    side = 'Black' if p['fen'].split()[1] == 'b' else 'White'
    return ('%s to move, mate in %s. Rated %d on lichess.\n\n<details>\n<summary>Answer</summary>\n<br>\n\n`%s`\n\n</details>\n\n[See the whole game in Shaxmat tahlili](%s)'
            % (side, WORDS[p['n']], p['r'], p['san'], p['url']))


def block(s, name, body):
    """Replaces what stands between <!-- name --> and <!-- /name -->."""
    return re.sub(r'(<!-- %s -->\n).*?(\n<!-- /%s -->)' % (name, name), lambda m: m.group(1) + body + m.group(2), s, flags=re.S)


def main(day=None):
    p = pick(day or datetime.date.today())
    for name, t in THEMES.items():
        open(os.path.join(ROOT, 'assets', 'puzzle-%s.svg' % name), 'w', encoding='utf-8', newline='\n').write(board(p, t))
    json.dump(p, open(os.path.join(ROOT, 'assets', 'puzzle.json'), 'w', encoding='utf-8', newline='\n'))
    q = os.path.join(ROOT, 'README.md')
    if os.path.exists(q):
        s = open(q, encoding='utf-8').read()
        open(q, 'w', encoding='utf-8', newline='\n').write(block(s, 'puzzle', text(p)))
    return p


if __name__ == '__main__':
    print(main(datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None))
