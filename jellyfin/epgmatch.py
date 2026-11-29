# Retag tvg-id in the playlist to TV-guide channel ids, using only guides for the channel's country.
# Usage: epgmatch.py <dir of guide .xml.gz files> <playlist.m3u>
import gzip,re,sys,glob,os,xml.etree.ElementTree as ET
from collections import Counter
epgdir,m3u=sys.argv[1],sys.argv[2]
BYC={'AU':['AU1'],
     'UK':['UK1','PlutoTV_gb','SamsungTVPlus_gb'],
     'US':['US2','PlutoTV_us','SamsungTVPlus_us','PLEX1','DISTROTV1','Roku_all','AMCCHANNELS1','PEACOCK1','RAKUTEN1','US_SPORTS1','US_LOCALS1']}
def norm(s): return re.sub(r'[^a-z0-9]','',re.sub(r'\b(hd|east)\b','',s.lower().replace('&','and')))
def variants(s):
    s0=re.sub(r'\s*[\(\[].*?[\)\]]','',s)
    out=[s,s0]
    for p in (r'^pluto tv ',r' pluto tv$',r'^samsung tv plus ',r' by .*$',r' tv$',r' channel$',r' network$',r'^the '):
        out.append(re.sub(p,'',s0,flags=re.I))
    seen=[];[seen.append(norm(v)) for v in out if norm(v) and norm(v) not in seen]; return seen
idx={}; ids={}
for f in glob.glob(epgdir+'/*.gz'):
    key=next((k for c in BYC.values() for k in c if k in f),None)
    if not key: continue
    idx[key]={}; ids[key]=set()
    for ev,el in ET.iterparse(gzip.open(f)):
        if el.tag=='channel':
            cid=el.get('id'); ids[key].add(cid)
            names=[d.text or '' for d in el.findall('display-name')]
            names.append(re.sub(r'\.(us2|us_locals1|uk|au|plex|[a-z]+\d)$','',cid).replace('plex.tv.','').replace('.',' '))
            for n in names:
                for v in variants(n): idx[key].setdefault(v,cid)
            el.clear()
        elif el.tag=='programme': el.clear()
lines=open(m3u).read().splitlines(); hit=Counter(); n=0; miss=[]
for i,l in enumerate(lines):
    if not l.startswith('#EXTINF'): continue
    n+=1; name=l.rsplit(',',1)[1]; c=re.search(r'tvg-country="(\w+)"',l).group(1)
    old=re.search(r'tvg-id="([^"]*)"',l).group(1); base=old.split('@')[0]
    if old.startswith('mjh-'): hit['Brisbane']+=1; continue
    new=None
    for k in BYC[c]:
        if k not in ids: continue
        if old in ids[k]: new=(k,old);break
        if base in ids[k]: new=(k,base);break
    if not new:
        for v in variants(name):
            for k in BYC[c]:
                if k in idx and v in idx[k]: new=(k,idx[k][v]);break
            if new: break
    if new:
        hit[new[0]]+=1; lines[i]=l.replace('tvg-id="%s"'%old,'tvg-id="%s"'%new[1].replace('"',''))
    else: miss.append(name)
open(m3u,'w').write('\n'.join(lines)+'\n')
print(n,'channels; with guide',sum(hit.values()),dict(hit.most_common()))
open(m3u+'.noguide.txt','w').write('\n'.join(miss)+'\n')
