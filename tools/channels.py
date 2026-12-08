#!/usr/bin/env python3
"""Pick, for every country in countries.txt, the channels Kimo's TV app shows (they have a stream) that some
guide website covers, and write channels.xml for iptv-org/epg's grabber plus map.json (channel -> countries).

Same rules as the TV app: the country's own channels, and channels broadcast to a region the country is in
(Latin America, ...) in one of its languages."""
import json, re, sys, urllib.request
from xml.sax.saxutils import escape

API = 'https://iptv-org.github.io/api/'


def get(name):
    with urllib.request.urlopen(API + name + '.json', timeout=120) as r:
        return json.load(r)


countries = [l.strip().upper() for l in open('countries.txt') if re.fullmatch(r'[A-Za-z]{2}', l.strip())]
cinfo = {c['code']: c for c in get('countries')}
regions = get('regions')
langs = {l['code']: l for l in get('languages')}
playable = {s['channel'] for s in get('streams') if s.get('channel')}
chans = {c['id']: c for c in get('channels') if c['id'] in playable and not c.get('is_nsfw') and not c.get('closed')}
area, flang = {}, {}
for f in get('feeds'):
    if f['channel'] in chans:
        area.setdefault(f['channel'], set()).update(f.get('broadcast_area') or [])
        flang.setdefault(f['channel'], set()).update(f.get('languages') or [])
guides = get('guides')

want = {}          # channel id -> set of countries
for cc in countries:
    regs = {'r/' + r['code'] for r in regions if cc in r['countries'] and r['code'] not in ('WW', 'UN')}
    my = set(cinfo.get(cc, {}).get('languages') or [])
    for cid, c in chans.items():
        a = area.get(cid, set())
        if c.get('country') == cc or 'c/' + cc in a or (a & regs and (not flang.get(cid) or flang[cid] & my)):
            want.setdefault(cid, set()).add(cc)

# one guide per channel: a site page for this country first ("ar#..."), then the site that covers the most channels
count = {}
for g in guides:
    if g['channel'] in want:
        count[g['site']] = count.get(g['site'], 0) + 1
best = {}
for g in guides:
    cid = g['channel']
    if cid not in want or not g.get('site_id'):
        continue
    local = any(str(g['site_id']).lower().startswith(cc.lower() + '#') for cc in want[cid])
    score = (1 if local else 0, count[g['site']])
    if cid not in best or score > best[cid][0]:
        best[cid] = (score, g)

out = ['<?xml version="1.0" encoding="UTF-8"?>', '<channels>']
for cid, (_, g) in sorted(best.items()):
    xid = cid + ('@' + g['feed'] if g.get('feed') else '')
    out.append(f'  <channel site="{escape(g["site"])}" site_id="{escape(str(g["site_id"]), {chr(34): "&quot;"})}" '
               f'lang="{escape(g.get("lang") or "")}" xmltv_id="{escape(xid)}">{escape(g.get("site_name") or cid)}</channel>')
out.append('</channels>')
open('channels.xml', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
json.dump({cid: sorted(want[cid]) for cid in best}, open('map.json', 'w'))
print(f'{len(best)} channels with a guide (of {len(want)} playable) for {", ".join(countries)};',
      'sites:', ', '.join(f'{s} {n}' for s, n in sorted(count.items(), key=lambda x: -x[1])[:8]))
