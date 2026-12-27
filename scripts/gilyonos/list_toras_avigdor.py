import urllib.request,json,concurrent.futures as cf,collections,re,urllib.parse
def g(p):
    for t in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(f'https://torasavigdor.org/wp-json/wp/v2/media?mime_type=application/pdf&per_page=100&page={p}&_fields=id,title,source_url,date,media_details',headers={'User-Agent':'library-research/1.0'}),timeout=50))
        except Exception as e: err=e
    print('fail',p,err);return []
with cf.ThreadPoolExecutor(4) as ex: L=[x for l in ex.map(g,range(1,44)) for x in l]
json.dump(L,open('ta.json','w'),ensure_ascii=False)
N=[urllib.parse.unquote(x['source_url'].rsplit('/',1)[1]) for x in L];print(len(L),collections.Counter(x['date'][:4] for x in L))
print(N[::61]);print(collections.Counter(re.sub(r'[\d_\-. ]+','#',n)[:22] for n in N).most_common(60))
