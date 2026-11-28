# Retag tvg-id in the playlist to TV-guide channel ids matched by name.
import gzip,re,sys,glob,os,xml.etree.ElementTree as ET
from collections import Counter
epgdir,m3u=sys.argv[1],sys.argv[2]
norm=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\b(hd|tv|channel|east|uk|us|usa|the|network|pluto|samsung)\b','',s.lower().replace('&','and')))
idx={}  # norm name -> (file, id)
order=sorted(glob.glob(epgdir+'/*.gz'))
srcs={}
for f in order:
    ids=set()
    for ev,el in ET.iterparse(gzip.open(f)):
        if el.tag=='channel':
            cid=el.get('id'); ids.add(cid)
            for d in el.findall('display-name'):
                k=norm(d.text or '')
                if k and k not in idx: idx[k]=(os.path.basename(f),cid)
            el.clear()
        elif el.tag=='programme': el.clear()
    srcs[os.path.basename(f)]=ids
lines=open(m3u).read().splitlines(); hit=Counter(); n=0
for i,l in enumerate(lines):
    if l.startswith('#EXTINF'):
        n+=1; name=l.rsplit(',',1)[1]
        m=idx.get(norm(name))
        if m:
            hit[m[0]]+=1
            lines[i]=re.sub(r'tvg-id="[^"]*"','tvg-id="%s"'%m[1].replace('"',''),l)
open(m3u,'w').write('\n'.join(lines)+'\n')
print(n,'channels; matched',sum(hit.values()),dict(hit))
