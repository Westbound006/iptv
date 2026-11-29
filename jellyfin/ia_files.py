# For each picked film, find the best MP4 on archive.org and write Jellyfin .strm files.
import json,sys,os,re,urllib.request,urllib.parse,concurrent.futures as cf
picked=json.load(open(sys.argv[1]))[:int(sys.argv[3])]; out=sys.argv[2]
def best(o):
    try:
        m=json.load(urllib.request.urlopen('https://archive.org/metadata/'+o['id'],timeout=30))
        fs=[f for f in m.get('files',[]) if f['name'].lower().endswith('.mp4')]
        if not fs: return o,None
        f=max(fs,key=lambda f:(('512kb' not in f['name'].lower()), int(f.get('size',0) or 0)))
        if int(f.get('size',0) or 0) < 50_000_000: return o,None   # skip shorts/clips
        return o,'https://archive.org/download/%s/%s'%(o['id'],urllib.parse.quote(f['name']))
    except Exception: return o,None
n=0
with cf.ThreadPoolExecutor(24) as ex:
    for o,url in ex.map(best,picked):
        if not url: continue
        t=re.sub(r'^(.*), (The|A|An)$',r'\2 \1',o['title'].strip())
        t=re.sub(r'\s*\(\d{4}\)\s*$','',t)
        t=re.sub(r'[\\/:*?"<>|]','',t).strip()[:90]
        d=os.path.join(out,f"{t} ({o['year']})"); os.makedirs(d,exist_ok=True)
        open(os.path.join(d,f"{t} ({o['year']}).strm"),'w').write(url+'\n'); n+=1
print(n,'films written')
