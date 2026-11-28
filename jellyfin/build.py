import json,sys,re
EXC=re.compile(r"(espa[nñ]ol|francais|latino|telemundo|unimas|univision|telenovela|^cine |investiga$|mas adrenalina|crimenes|extrema tv|tortues|payvand|mega tv|video mix|brit asia|der tv|afrobeat|his glory|world harvest|^tct$|the walk tv|dove channel|scientology|light & love|positiv tv|girlfriends films|ntd tv|cbn|daystar|inspiration|hillsong)",re.I)
res=[o for o in json.load(open(sys.argv[1])) if o['check'].startswith('ok') and not EXC.search(o['name'])]
def q(o):
    m=re.search(r'(\d+)p',o.get('quality') or o['title'] or ''); return int(m.group(1)) if m else 0
best={}
for o in res:
    k=o['id'].split('@')[0]
    score=(o['check']=='ok', 'Geo-blocked' not in o['labels'], 'Not 24/7' not in o['labels'], q(o), 'HEVC' not in o['title'])
    if k not in best or score>best[k][0]: best[k]=(score,o)
CN={'AU':'Australia','UK':'United Kingdom','US':'USA'}
order={'AU':0,'UK':1,'US':2}
chans=sorted((o for _,o in best.values()),key=lambda o:(order[o['country']],o['name'].lower()))
L=['#EXTM3U url-tvg="https://iptv-org.github.io/epg/guides/au.xml,https://iptv-org.github.io/epg/guides/uk.xml,https://iptv-org.github.io/epg/guides/us.xml"']
for o in chans:
    cat=(o['cats'][0].title() if o['cats'] else 'General')
    grp=CN[o['country']]
    L.append(f'#EXTINF:-1 tvg-id="{o["id"]}" tvg-name="{o["name"]}" tvg-country="{o["country"]}" group-title="{grp}",{o["name"]}')
    if o['ua']: L.append('#EXTVLCOPT:http-user-agent='+o['ua'])
    if o['ref']: L.append('#EXTVLCOPT:http-referrer='+o['ref'])
    L.append(o['url'])
open(sys.argv[2],'w').write('\n'.join(L)+'\n')
from collections import Counter
print(len(chans),Counter(o['country'] for o in chans))
print('AU:',', '.join(o['name'] for o in chans if o['country']=='AU'))
print('UK:',', '.join(o['name'] for o in chans if o['country']=='UK'))
