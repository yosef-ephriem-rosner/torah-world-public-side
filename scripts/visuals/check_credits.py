"""Second reading of every picture license, at the source. Prints one line for each picture: file, license in our data, license at the source.
iNaturalist: the public record of the photo (its web page refuses scripts) and, as a second witness, the same photo's record at GBIF.
Commons: the file page. Wellcome, The Met, Cleveland: the museum's own record."""
import json, os, re, sys, time, urllib.parse, urllib.request, html
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
def g(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'ImageLicenseCheck/1.0'}), timeout=40).read().decode('utf8', 'replace')
        except Exception as e: err = e; time.sleep(3 * (i + 1))
    raise err
def one(kv):
    f, c = kv; u = c['url']
    try:
        if 'inaturalist' in u:
            o = json.loads(g('https://api.inaturalist.org/v1/observations/' + c['obs'].split('/')[-1]))['results'][0]
            p = [x for x in o['photos'] if str(x['id']) == u.split('/')[-1]][0]
            r = [p['license_code'], o['taxon']['name'], o['quality_grade']]
            j = json.loads(g('https://api.gbif.org/v1/occurrence/search?datasetKey=50c9509d-22c7-4a22-a47d-8c48425ef4a7&catalogNumber=' + c['obs'].split('/')[-1]))
            m = [x.get('license') for z in j['results'] for x in z.get('media', []) if u.split('/')[-1] in (x.get('identifier', '') + x.get('references', ''))]
            r.append('GBIF: ' + (m[0] if m else 'no record'))
            ok = p['license_code'] == c['license'] and o['taxon']['name'].startswith(c['taxon'].split(' ')[0])
        elif 'commons.wikimedia' in u:
            h = g(urllib.parse.quote(u, safe=":/(),;'")).replace('&#95;', '_'); r = re.findall(r'class="licensetpl_short"[^>]*>([^<]+)<', h)
            ok = any(c['license'].lower().replace('-', ' ') == html.unescape(x).strip().lower().replace('-', ' ') for x in r)
        elif 'wellcomecollection' in u:
            d = json.loads(g('https://api.wellcomecollection.org/catalogue/v2/works/' + u.split('/')[-1] + '?include=items'))
            r = [l['license']['id'] for i in d['items'] for l in i['locations'] if l.get('license')]; ok = ('pdm' in r) == (c['license'] == 'Public domain')
        elif 'clevelandart' in u:
            d = json.loads(g('https://openaccess-api.clevelandart.org/api/artworks/' + u.split('/')[-1]))['data']; r = [d['share_license_status']]; ok = r == ['CC0'] and c['license'] == 'CC0'
        elif 'metmuseum' in u:
            d = json.loads(g('https://collectionapi.metmuseum.org/public/collection/v1/objects/' + u.split('/')[-1])); r = ['isPublicDomain', d['isPublicDomain']]; ok = d['isPublicDomain']
        else: r = ['?']; ok = False
    except Exception as e: r = [repr(e)[:80]]; ok = False
    return ok, f, c['license'], r, u
if __name__ == '__main__':
    d = json.load(open(os.path.join(HERE, 'credits_shabbat2.json'), encoding='utf8')); bad = 0
    want = sys.argv[1:]
    with ThreadPoolExecutor(6) as ex:
        for ok, f, l, r, u in ex.map(one, [x for x in d.items() if not want or any(x[0].startswith(w) for w in want)]):
            bad += not ok; print('OK ' if ok else 'BAD', f, '|', l, '|', r, '|', u)
    print('not in order:', bad)
