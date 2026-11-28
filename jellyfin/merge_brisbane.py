# Put Matt Huisman's free Brisbane channels at the top of the playlist (minus non-English/radio),
# and drop our own Australian entries that duplicate them.
import re,sys,urllib.request
m3u=sys.argv[1]
src=urllib.request.urlopen('https://i.mjh.nz/au/Brisbane/raw-tv.m3u8',timeout=30).read().decode()
EXC=re.compile(r'^SBS (Arabic|South Asian|PopAsia|Radio)',re.I)
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower().replace('channel','').replace('#',''))
bris=[];names=set();cur=None
for l in src.splitlines():
    if l.startswith('#EXTINF'):
        name=l.rsplit(',',1)[1].strip()
        tid=re.search(r'tvg-id="([^"]*)"',l).group(1); logo=re.search(r'tvg-logo="([^"]*)"',l); chno=re.search(r'tvg-chno="([^"]*)"',l)
        cur=None if EXC.search(name) else (name,tid,logo.group(1) if logo else '',chno.group(1) if chno else '')
    elif l.startswith('http') and cur:
        name,tid,logo,chno=cur; names.add(norm(name))
        bris.append(f'#EXTINF:-1 tvg-id="{tid}" tvg-name="{name}" tvg-logo="{logo}" tvg-chno="{chno}" tvg-country="AU" group-title="Australia",{name}\n{l}')
        cur=None
out=[];skip=False;dropped=[]
lines=open(m3u).read().splitlines()
hdr=lines[0]; i=1
while i<len(lines):
    l=lines[i]
    if l.startswith('#EXTINF'):
        j=i+1
        while j<len(lines) and lines[j].startswith('#'): j+=1
        name=l.rsplit(',',1)[1]
        if 'tvg-country="AU"' in l and norm(name) in names or norm(name) in {'channel9','abcnews','abckids','abcentertains','10','abctv'} and 'tvg-country="AU"' in l:
            dropped.append(name)
        else: out+=lines[i:j+1]
        i=j+1
    else: i+=1
open(m3u,'w').write('#EXTM3U\n'+'\n'.join(bris)+'\n'+'\n'.join(out)+'\n')
print('brisbane',len(bris),'dropped dup AU',dropped)
