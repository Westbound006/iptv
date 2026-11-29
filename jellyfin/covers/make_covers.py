import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
F=sys.argv[1]; W,H=1280,720
def font(path,size,idx=0): return ImageFont.truetype(path,size,index=idx)
FUT='/System/Library/Fonts/Supplemental/Futura.ttc'; AV='/System/Library/Fonts/Avenir Next.ttc'
def fill(im,w,h):
    return ImageOps.fit(im,(w,h),Image.LANCZOS,centering=(0.5,0.4))
def text_c(d,y,s,f,fill,spacing=0):
    if spacing:
        widths=[d.textlength(c,font=f) for c in s]; tw=sum(widths)+spacing*(len(s)-1); x=(W-tw)/2
        for c,w in zip(s,widths): d.text((x,y),c,font=f,fill=fill); x+=w+spacing
    else:
        tw=d.textlength(s,font=f); d.text(((W-tw)/2,y),s,font=f,fill=fill)
# --- Free Films: 4 film stills in strips, warm duotone, title over a dark band
picks=['f1_300','f2_700','f4_700','f5_700']
base=Image.new('RGB',(W,H),(12,10,8)); sw=W//4
for i,p in enumerate(picks):
    im=fill(Image.open(f'{F}/{p}.jpg').convert('L'),sw,H)
    im=ImageOps.colorize(ImageEnhance.Contrast(im).enhance(1.15),(18,12,6),(250,228,190))
    base.paste(im,(i*sw,0))
ov=Image.new('L',(W,H),0); od=ImageDraw.Draw(ov)
for y in range(H):
    t=abs(y-H*0.52)/(H*0.52); od.line([(0,y),(W,y)],fill=int(215*(1-t)**1.4))
base=Image.composite(Image.new('RGB',(W,H),(10,8,6)),base,ov)
d=ImageDraw.Draw(base)
for i in range(1,4): d.line([(i*sw,0),(i*sw,H)],fill=(10,8,6),width=6)
text_c(d,250,'FREE FILMS',font(FUT,128,2),(247,232,200),spacing=10)
d.line([(W/2-90,410),(W/2+90,410)],fill=(214,170,92),width=3)
text_c(d,428,'CLASSIC CINEMA · PUBLIC DOMAIN',font(AV,34,0),(214,190,150),spacing=4)
base.save(f'{F}/free_films_cover.jpg',quality=90)
# --- Live TV: deep navy gradient, glowing title, LIVE badge, countries
lt=Image.new('RGB',(W,H)); ld=ImageDraw.Draw(lt)
for y in range(H):
    t=y/H; ld.line([(0,y),(W,y)],fill=(int(14+10*t),int(20+8*t),int(48-14*t)))
glow=Image.new('L',(W,H),0); gd=ImageDraw.Draw(glow); gd.ellipse([W*0.18,H*0.05,W*0.82,H*0.95],fill=90)
glow=glow.filter(ImageFilter.GaussianBlur(140))
lt=Image.composite(Image.new('RGB',(W,H),(70,60,170)),lt,glow)
ld=ImageDraw.Draw(lt)
# simple TV outline
cx,cy=W/2,190; ld.rounded_rectangle([cx-95,cy-62,cx+95,cy+62],radius=18,outline=(235,238,255),width=7)
ld.line([(cx-40,cy-100),(cx,cy-66)],fill=(235,238,255),width=6); ld.line([(cx+40,cy-100),(cx,cy-66)],fill=(235,238,255),width=6)
text_c(ld,300,'LIVE TV',font(FUT,140,2),(245,246,255),spacing=12)
bf=font(AV,34,0); label='LIVE'; bw=ld.textlength(label,font=bf)+86; bx=(W-bw)/2; by=490
ld.rounded_rectangle([bx,by,bx+bw,by+58],radius=29,fill=(225,38,52))
ld.ellipse([bx+26,by+20,bx+44,by+38],fill=(255,255,255)); ld.text((bx+58,by+8),label,font=bf,fill=(255,255,255))
text_c(ld,585,'AUSTRALIA  ·  UNITED KINGDOM  ·  UNITED STATES',font(AV,30,0),(190,198,235),spacing=3)
lt.save(f'{F}/live_tv_cover.jpg',quality=90)
