import json,re,glob,sys
A=sys.argv[1]; REPO=sys.argv[2]; OUT=sys.argv[3]
C={c['id']:c for c in json.load(open(A+'/channels.json'))}
F={}
for f in json.load(open(A+'/feeds.json')): F[(f['channel'],f['id'])]=f; F.setdefault((f['channel'],None),[]) if False else None
mainfeed={}
for f in json.load(open(A+'/feeds.json')):
    if f['is_main'] or f['channel'] not in mainfeed: mainfeed.setdefault(f['channel'],f) if not f['is_main'] else mainfeed.__setitem__(f['channel'],f)
streams=json.load(open(A+'/streams.json'))
# add streams from local repo files too
for p in glob.glob(REPO+'/streams/*.m3u'):
    cur=None
    for line in open(p,encoding='utf-8',errors='ignore'):
        line=line.strip()
        if line.startswith('#EXTINF'):
            m=re.search(r'tvg-id="([^"]*)"',line); cur=m.group(1) if m else ''
            title=line.rsplit(',',1)[-1]
        elif line and not line.startswith('#') and cur is not None:
            ch,_,feed=cur.partition('@')
            streams.append({'channel':ch or None,'feed':feed or None,'title':title,'url':line,'quality':None,'labels':[],'user_agent':None,'referrer':None})
            cur=None
BAD={'religious','xxx'}
RELIG=re.compile(r'\b(church|gospel|christ|jesus|bible|faith|god|catholic|ewtn|tbn|daystar|3abn|islam|quran|hindu|sikh|prayer|ministr|worship|praise|hope channel|sanctuary|salvation|messiah|torah|jewish|amen|sangat|akaal|khalsa|peace tv|noor|madani|aastha|sanskar|vedic|krishna|iskcon|light tv|word network|cbn|hillsong|inspiration|joy tv|revelation|salt|zion)\b',re.I)
ADULT=re.compile(r'\b(xxx|adult|playboy|erotic|porn|hustler|brazzers|vivid|redlight|private tv|penthouse|babe)\b',re.I)
seen=set(); out=[]; rej={}
for s in streams:
    ch=C.get(s['channel'])
    if not ch: continue
    if ch['country'] not in ('AU','UK','US') or ch.get('closed'): continue
    feed=F.get((ch['id'],s['feed'])) or mainfeed.get(ch['id'])
    langs=set(feed['languages']) if feed else set()
    why=None
    if ch['is_nsfw'] or set(ch['categories'])&BAD: why='cat'
    elif RELIG.search(ch['name']+' '+s['title']) or ADULT.search(ch['name']+' '+s['title']): why='name'
    elif ch['id'].startswith('S4C'): pass
    elif langs!={'eng'}: why='lang'
    if why: rej[why]=rej.get(why,0)+1; continue
    if s['url'] in seen: continue
    seen.add(s['url'])
    out.append({'id':ch['id']+('@'+s['feed'] if s['feed'] else ''),'name':ch['name'],'title':s['title'],'country':ch['country'],'cats':ch['categories'],'url':s['url'],'ua':s.get('user_agent'),'ref':s.get('referrer'),'labels':s.get('labels') or [],'quality':s.get('quality')})
json.dump(out,open(OUT,'w'),indent=0)
from collections import Counter
print(len(out),'candidates',Counter(o['country'] for o in out),'rejected',rej)
print([o['title'] for o in out if 'S4C' in o['id']])
