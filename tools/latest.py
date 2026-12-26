"""Writes the "Latest" list in the README: releases of the public repositories plus the entries in assets/latest.json. Standard library only."""
import datetime
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puzzle import ROOT, block

USER, SHOW = 'burhoniddinoff', 5
RELEASES = {'akuma-notch': ('notch, dock and widgets for Windows', "Windows uchun notch, dok va vidjetlar"),
            'bot-window': ('a Windows app for running a Telegram bot', "Telegram botni boshqarish uchun Windows ilovasi")}
NEWS = {'akuma-notch v0.45.2': ('window snapping, drawing on screenshots, the lock screen', "oynani joylash, skrinshotga chizish, qulf ekrani"),
        'bot-window v2.8.0': ('a free download, a new chat view with a voice player', "bepul yuklab olinadi, yangi suhbat ko'rinishi va ovoz pleyeri")}  # what a release brought; without an entry the line says what the program is
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def releases():
    """The newest release of each public repository; an unreachable API only means that this part is kept from the last run."""
    kept, out = os.path.join(ROOT, 'assets', 'releases.json'), []
    try:
        for repo, (text, uz) in RELEASES.items():
            q = urllib.request.Request('https://api.github.com/repos/%s/%s/releases/latest' % (USER, repo), headers={'Accept': 'application/vnd.github+json', 'User-Agent': USER})
            if os.environ.get('GITHUB_TOKEN'):
                q.add_header('Authorization', 'Bearer ' + os.environ['GITHUB_TOKEN'])
            r = json.load(urllib.request.urlopen(q, timeout=20))
            text, uz = NEWS.get(repo + ' ' + r['tag_name'], (text, uz))
            out.append({'date': r['published_at'][:10], 'name': r['name'], 'url': r['html_url'], 'text': text, 'uz': uz})
        json.dump(out, open(kept, 'w', encoding='utf-8', newline='\n'), indent=1)
    except Exception as e:
        print('releases:', e)
        out = json.load(open(kept, encoding='utf-8')) if os.path.exists(kept) else []
    return out


def text(items, today):
    rows = []
    for x in sorted(items, key=lambda x: x['date'], reverse=True)[:SHOW]:
        d = datetime.date.fromisoformat(x['date'])
        name = '[%s](%s)' % (x['name'], x['url']) if x.get('url') else '**%s**' % x['name']
        rows.append('- %s, %d %s%s: %s' % (name, d.day, MONTHS[d.month - 1], '' if d.year == today.year or (today - d).days < 120 else ' %d' % d.year, x['text']))
    return '\n'.join(rows)


def main():
    items = releases() + json.load(open(os.path.join(ROOT, 'assets', 'latest.json'), encoding='utf-8'))  # on the same day a release comes first
    q = os.path.join(ROOT, 'README.md')
    s = open(q, encoding='utf-8').read()
    open(q, 'w', encoding='utf-8', newline='\n').write(block(s, 'latest', text(items, datetime.date.today())))


if __name__ == '__main__':
    main()
