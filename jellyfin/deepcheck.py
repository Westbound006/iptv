# Test every stream in an M3U down to an actual video segment; print failures.
import re,sys,ssl,urllib.request,concurrent.futures as cf
from urllib.parse import urljoin
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36'
def get(url,ua,ref,n):
    h={'User-Agent':ua or UA}
    if ref: h['Referer']=ref
    r=urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=12,context=ctx); return r.geturl(),r.read(n)
def chk(e):
    name,url,ua,ref=e
    try:
        for depth in range(4):
            final,b=get(url,ua,ref,200000); t=b.decode('utf-8','ignore')
            if '#EXTM3U' not in t[:300]:
                return e,('ok' if len(b)>500 else 'tiny')
            if '.mpd' in url: return e,'ok'
            lines=[l.strip() for l in t.splitlines() if l.strip() and not l.startswith('#')]
            if not lines: return e,'empty'
            url=urljoin(final,lines[-1] if '#EXTINF' in t else lines[0])
        return e,'deep'
    except Exception as x: return e,'err %s'%getattr(x,'code',type(x).__name__)
ents=[];name=ua=ref=None
for l in open(sys.argv[1]).read().splitlines():
    if l.startswith('#EXTINF'): name=l.rsplit(',',1)[1]; ua=ref=None
    elif l.startswith('#EXTVLCOPT:http-user-agent='): ua=l.split('=',1)[1]
    elif l.startswith('#EXTVLCOPT:http-referrer='): ref=l.split('=',1)[1] or None
    elif l.startswith('http') and name: ents.append((name,l,ua,ref)); name=None
bad=[]
with cf.ThreadPoolExecutor(64) as ex:
    for e,r in ex.map(chk,ents):
        if r!='ok': bad.append((e[1],e[0],r))
open(sys.argv[2],'w').write('\n'.join(u for u,_,_ in bad))
print(len(ents),'tested;',len(bad),'fail'); print('; '.join(f'{n} ({r})' for _,n,r in bad[:400]))
