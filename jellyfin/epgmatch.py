# Retag tvg-id in the playlist to TV-guide channel ids, using only guides for the channel's country.
import gzip,re,sys,glob,os,xml.etree.ElementTree as ET
from collections import Counter
epgdir,m3u=sys.argv[1],sys.argv[2]
BYC={'AU':['AU1'],'UK':['UK1','PlutoTV_gb','SamsungTVPlus_gb'],'US':['US2','PlutoTV_us','SamsungTVPlus_us','PLEX1','DISTROTV1']}
norm=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\b(hd|east)\b','',s.lower().replace('&','and')))
idx={}; ids={}
for f in glob.glob(epgdir+'/*.gz'):
    key=next(k for c in BYC.values() for k in c if k in f)
    idx[key]={}; ids[key]=set()
    for ev,el in ET.iterparse(gzip.open(f)):
        if el.tag=='channel':
            cid=el.get('id'); ids[key].add(cid)
            for d in el.findall('display-name'):
                idx[key].setdefault(norm(d.text or ''),cid)
            idx[key].setdefault(norm(re.sub(r'\.(us2|uk|au|plex)$','',cid).replace('plex.tv.','').replace('.',' ')),cid)
            el.clear()
        elif el.tag=='programme': el.clear()
lines=open(m3u).read().splitlines(); hit=Counter(); n=0
for i,l in enumerate(lines):
    if not l.startswith('#EXTINF'): continue
    n+=1; name=l.rsplit(',',1)[1]; c=re.search(r'tvg-country="(\w+)"',l).group(1)
    old=re.search(r'tvg-id="([^"]*)"',l).group(1); base=old.split('@')[0]
    new=None
    for k in BYC[c]:
        if old in ids[k]: new=(k,old);break
        if base in ids[k]: new=(k,base);break
    if not new:
        for k in BYC[c]:
            if norm(name) in idx[k]: new=(k,idx[k][norm(name)]);break
    if new:
        hit[new[0]]+=1; lines[i]=l.replace('tvg-id="%s"'%old,'tvg-id="%s"'%new[1].replace('"',''))
open(m3u,'w').write('\n'.join(lines)+'\n')
print(n,'channels; with guide',sum(hit.values()),dict(hit))
