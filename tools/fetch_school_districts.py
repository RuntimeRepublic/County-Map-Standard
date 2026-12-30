#!/usr/bin/env python3
"""Download the national NCES "School District Office Locations" list as one CSV per school year.

Source: NCES EDGE Public LEA geocodes, ArcGIS REST service
  https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_GEOCODE_PUBLICLEA_<YYZZ>/MapServer/0
Public domain (U.S. government work). No installs: Python standard library only.

  python3 tools/fetch_school_districts.py            # newest year NCES has published, if we don't have it yet
  python3 tools/fetch_school_districts.py --year 2425
  python3 tools/fetch_school_districts.py --selftest # offline check of the paging and CSV code
Writes reference/school-districts/<20YY-YY>.csv and prints the path, or prints nothing new.
"""
import csv, datetime, io, json, os, sys, urllib.parse, urllib.request

BASE = 'https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_GEOCODE_PUBLICLEA_{code}/MapServer/0'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reference', 'school-districts')
# Columns we keep when NCES has them (names vary a little by year); if none match, every column is kept.
KEEP = ['LEAID', 'NAME', 'OPSTFIPS', 'STFIP', 'STATE', 'STREET', 'CITY', 'ZIP', 'CNTY', 'NMCNTY', 'LAT', 'LON', 'LOCALE', 'SCHOOLYEAR']
PAGE = 1000


def get_json(url, params):
    q = url + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(q, headers={'User-Agent': 'RuntimeRepublic County-Map-Standard (github.com/RuntimeRepublic/County-Map-Standard)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


def label(code):  # '2425' -> '2024-25'
    return '20%s-%s' % (code[:2], code[2:])


def year_codes(today=None):
    y = (today or datetime.date.today()).year % 100
    return ['%02d%02d' % (a, a + 1) for a in range(y, y - 5, -1)]


def exists(code, fetch=get_json):
    try:
        d = fetch(BASE.format(code=code), {'f': 'json'})
        return 'error' not in d and bool(d.get('fields'))
    except Exception:
        return False


def rows(code, fetch=get_json):
    url = BASE.format(code=code) + '/query'
    off, out = 0, []
    while True:
        d = fetch(url, {'where': '1=1', 'outFields': '*', 'returnGeometry': 'false', 'f': 'json',
                        'orderByFields': 'OBJECTID', 'resultOffset': off, 'resultRecordCount': PAGE})
        if 'error' in d:
            raise SystemExit('NCES error: %s' % d['error'])
        feats = d.get('features') or []
        out += [f.get('attributes') or {} for f in feats]
        if not feats or not d.get('exceededTransferLimit') and len(feats) < PAGE:
            return out
        off += len(feats)


def to_csv(recs):
    if not recs:
        return ''
    have = list(recs[0].keys())
    cols = [c for c in KEEP if c in have] or [c for c in have if c not in ('OBJECTID', 'Shape', 'SHAPE')]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(cols)
    for r in sorted(recs, key=lambda r: str(r.get('LEAID', ''))):
        w.writerow(['' if r.get(c) is None else r.get(c) for c in cols])
    return buf.getvalue()


def selftest():
    data = [{'OBJECTID': i, 'LEAID': '06%05d' % i, 'NAME': 'District %d' % i, 'STATE': 'CA', 'LAT': 33.9, 'LON': -117.3, 'Extra': 'x'} for i in range(2500)]

    def fake(url, p):
        if url.endswith('/query'):
            o, n = p['resultOffset'], p['resultRecordCount']
            chunk = data[o:o + n]
            return {'features': [{'attributes': a} for a in chunk], 'exceededTransferLimit': o + n < len(data)}
        return {'fields': [{'name': 'LEAID'}]} if '2526' in url else {'error': {'code': 404}}

    assert year_codes(datetime.date(2026, 12, 30))[:2] == ['2627', '2526']
    assert [c for c in year_codes(datetime.date(2026, 12, 30)) if exists(c, fake)] == ['2526']
    recs = rows('2526', fake)
    assert len(recs) == 2500, len(recs)
    text = to_csv(recs)
    head = text.split('\n')[0]
    assert head == 'LEAID,NAME,STATE,LAT,LON', head
    assert text.count('\n') == 2501
    assert label('2526') == '2025-26'
    print('selftest ok')


def main(argv):
    if '--selftest' in argv:
        return selftest()
    codes = [argv[argv.index('--year') + 1]] if '--year' in argv else year_codes()
    for code in codes:
        path = os.path.join(OUT, label(code) + '.csv')
        if os.path.exists(path):
            return  # we already have the newest year NCES has (or the one asked for)
        if not exists(code):
            continue
        text = to_csv(rows(code))
        if text.count('\n') < 1000:
            raise SystemExit('Only %d rows for %s; not saving.' % (text.count('\n') - 1, label(code)))
        os.makedirs(OUT, exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        print(os.path.relpath(path))
        return


if __name__ == '__main__':
    main(sys.argv[1:])
