import json,sys,urllib.request,ssl,concurrent.futures as cf
from urllib.parse import urljoin
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
items=json.load(open(sys.argv[1]))
def get(url,ua,ref,n=4096):
    h={'User-Agent':ua or 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
    if ref: h['Referer']=ref
    r=urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=12,context=ctx)
    return r.status,r.geturl(),r.read(n)
def chk(o):
    try:
        st,final,b=get(o['url'],o['ua'],o['ref'],65536)
        t=b.decode('utf-8','ignore')
        if '#EXTM3U' not in t[:200]:
            return o,('ok-bin' if st==200 and len(b)>1000 else 'bad-content')
        # follow first variant/segment one level
        lines=[l.strip() for l in t.splitlines() if l.strip() and not l.startswith('#')]
        if not lines: return o,'empty'
        st2,_,b2=get(urljoin(final,lines[0]),o['ua'],o['ref'],2048)
        return o,('ok' if st2==200 and len(b2)>0 else 'sub-%s'%st2)
    except Exception as e:
        return o,'err:'+type(e).__name__+':'+str(getattr(e,'code',''))
res=[]
with cf.ThreadPoolExecutor(64) as ex:
    for o,r in ex.map(chk,items):
        o['check']=r; res.append(o)
json.dump(res,open(sys.argv[2],'w'))
from collections import Counter
print(Counter(r['check'].split(':')[0] for r in res))
print(Counter(r['country'] for r in res if r['check'].startswith('ok')))
