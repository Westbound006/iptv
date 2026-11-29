# Remove shopping channels (iptv-org 'shop' category or shopping-network names).
import json,re,sys
KEEP={'Magnificent Movies Network','Timeless TV','30A The Beach Show'}
shop={o['name'] for o in json.load(open(sys.argv[2])) if 'shop' in o['cats']}-KEEP
RX=re.compile(r'\b(qvc\d?|hsn\d?|shop lc|shopping|jewelry tv|tjc|shophq|ideal world)\b',re.I)
L=open(sys.argv[1]).read().split('\n');o=[];i=0;gone=[]
while i<len(L):
    l=L[i]
    if l.startswith('#EXTINF'):
        n=l.rsplit(',',1)[1]
        if n not in KEEP and (n in shop or RX.search(n)):
            gone.append(n); i+=1
            while L[i].startswith('#'): i+=1
            i+=1; continue
    o.append(l); i+=1
open(sys.argv[1],'w').write('\n'.join(o)); print(len(gone),sorted(gone))
