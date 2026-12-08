#!/usr/bin/env python3
"""guide.xml (XMLTV from iptv-org/epg) -> guides/<CC>.json, small enough for the TV to download daily.

Format: {"t": generated (unix s), "ch": {"<channel id>": [[start, stop, "title", "category"], ...]}}
Times are unix seconds (UTC). Only from 3 hours ago to 36 hours ahead are kept."""
import json, os, re, time, datetime
import xml.etree.ElementTree as ET


def ts(s):
    s = (s or '').strip()
    d = datetime.datetime.strptime(s[:14], '%Y%m%d%H%M%S')
    off = s[14:].strip() or '+0000'
    sign = 1 if off[0] == '+' else -1
    delta = datetime.timedelta(hours=int(off[1:3]), minutes=int(off[3:5]))
    return int((d.replace(tzinfo=datetime.timezone.utc) - sign * delta).timestamp())


def fix(t):
    """Repair accents some guide sites send broken: UTF-8 read as Latin-1 ("CÃ³digo"), or its first byte lost ("esp�­ritu")."""
    if '�' in t:
        t = re.sub('�([-¿])', lambda m: bytes([0xC3, ord(m.group(1))]).decode('utf-8', 'replace'), t).replace('�', '')
    if re.search('[ÂÃ][-¿]', t):
        try:
            t = t.encode('latin-1').decode('utf-8')
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return re.sub(r'\s+', ' ', t).strip(' -')


now = time.time()
cmap = json.load(open('map.json'))
progs = {}
if os.path.exists('guide.xml'):
    for p in ET.parse('guide.xml').getroot().iter('programme'):
        try:
            a, b = ts(p.get('start')), ts(p.get('stop'))
        except Exception:
            continue
        if b < now - 3 * 3600 or a > now + 36 * 3600:
            continue
        cid = (p.get('channel') or '').split('@')[0]
        t = fix(p.findtext('title') or '')
        if not t:
            continue
        progs.setdefault(cid, set()).add((a, b, t[:90], fix(p.findtext('category') or '')[:30]))
per = {}
for cid, items in progs.items():
    for cc in cmap.get(cid, []):
        per.setdefault(cc, {})[cid] = [list(x) for x in sorted(items)]
os.makedirs('guides', exist_ok=True)
for cc in sorted({c for v in cmap.values() for c in v}):
    ch = per.get(cc, {})
    json.dump({'t': int(now), 'ch': ch}, open(f'guides/{cc}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'guides/{cc}.json: {len(ch)} channels, {sum(len(v) for v in ch.values())} programmes')
