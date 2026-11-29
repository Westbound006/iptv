# Pick likely public-domain English feature films from the Internet Archive search results.
import json,re,sys,glob
docs=[]
for f in sorted(glob.glob(sys.argv[1]+'/s*.json')): docs+=json.load(open(f))['response']['docs']
BAD=re.compile(r'\b(sex|nude|nudist|erotic|porn|stag|burlesque|striptease|bible|jesus|christ|gospel|church|god|faith|religio|sermon|catholic|evangel|propaganda|nazi|hitler|trailer|compilation|child bride|birth of a nation|maniac|marihuana|marijuana|reefer|cocaine|narcotic|exploitation)\b',re.I)
# Not English: foreign dialogue or foreign-language title cards (checked by hand).
NONENG=re.compile(r'gelschlagen|breaking with old ideas|potyomkin|potemkin|h.xan|^napoleon$|fukkatsu',re.I)
def s(x): return ' '.join(x) if isinstance(x,list) else (x or '')
out=[];seen=set()
for d in docs:
    t=s(d.get('title')).strip(); y=d.get('year'); lic=s(d.get('licenseurl')); lang=s(d.get('language')).lower()
    try: y=int(str(y)[:4])
    except: y=None
    pd=('publicdomain' in lic) or ('creativecommons' in lic) or (y and y<=1929)
    if not pd or not y: continue
    if lang and not re.search(r'eng|en\b|english',lang): continue
    if BAD.search(t+' '+s(d.get('subject'))): continue
    if NONENG.search(t) or (lang and re.search(r'subtit|japanese|cantonese|spanish|french|danish',lang)): continue
    key=re.sub(r'[^a-z0-9]','',t.lower())+str(y)
    if key in seen: continue
    seen.add(key); out.append({'id':d['identifier'],'title':t,'year':y})
json.dump(out,open(sys.argv[2],'w'))
print(len(docs),'searched;',len(out),'kept'); print([f"{o['title'][:40]} ({o['year']})" for o in out[:40]])
