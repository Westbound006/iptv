# Hand-picked guide ids for channels whose names don't match their guide entry.
import re,sys
A={('UK','BBC One'):'BBC.One.Lon.HD.uk',('UK','CNBC UK'):'CNBC.HD.uk',('UK','CNBC Europe'):'CNBC.uk',('UK','TalkTV'):'TalkRadio.(TalkTV).uk',
   ('US','PBS'):'PBS.Stream.us2',('US','Reelz'):'ReelzChannel.HD.us2',('US','Showtime'):'Paramount+.with.Showtime.HD.us2',
   ('US','E!'):'E!.Entertainment.Television.HD.us2',('US','Fox Sports 1'):'FS1.HD.us2'}
L=open(sys.argv[1]).read().splitlines();n=0
for i,l in enumerate(L):
    if l.startswith('#EXTINF'):
        k=(re.search(r'tvg-country="(\w+)"',l).group(1),l.rsplit(',',1)[1])
        if k in A: L[i]=re.sub(r'tvg-id="[^"]*"','tvg-id="%s"'%A[k],l);n+=1
open(sys.argv[1],'w').write('\n'.join(L)+'\n');print('aliased',n)
