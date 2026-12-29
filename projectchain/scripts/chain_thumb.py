import sys; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S='/tmp/claude-0/s/085283295325/scratchpad/thout/'; W,H=1080,1920; F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
a,b=[Image.open(S+n).convert('RGB').resize((W,H),Image.LANCZOS) for n in ('0001.jpg','0002.jpg')]
def pop(i): return ImageEnhance.Contrast(ImageEnhance.Color(i).enhance(1.25)).enhance(1.12)
a=pop(a.crop((40,395,1040,1400)).resize((W,1085),Image.LANCZOS)); b=ImageEnhance.Brightness(pop(b.crop((90,700,930,1708)).resize((W,1296),Image.LANCZOS))).enhance(1.18)
im=Image.new('RGB',(W,H)); im.paste(a,(0,0)); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(0,1085),(W,965),(W,H),(0,H)],fill=255); L=Image.new('RGB',(W,H)); L.paste(b,(0,915)); im.paste(L,(0,0),m)
d=ImageDraw.Draw(im); d.line([(-10,1086),(W+10,964)],fill=(255,214,0),width=16)
def t(s,y,size,fill,rot=0):
    f=ImageFont.truetype(F,size)
    while f.getlength(s)>W-90: size-=4; f=ImageFont.truetype(F,size)
    g=Image.new('RGBA',(W,int(size*3)),(0,0,0,0)); ImageDraw.Draw(g).text((W/2,size*1.5),s,font=f,fill=fill,anchor='mm',stroke_width=int(size*.11),stroke_fill=(0,0,0,255)); sh=Image.new('RGBA',g.size,(0,0,0,0)); sh.putalpha(g.getchannel('A').filter(ImageFilter.GaussianBlur(14)))
    g2=Image.alpha_composite(sh,g).rotate(rot,resample=Image.BICUBIC); im.paste(g2,(0,y-g2.height//2),g2)
t('CHAIN KHEENCHI?',1025,128,(255,255,255,255),6.3); t('1 SAAL TAK JAIL!',1690,190,(255,222,0,255))
im.save('/home/user/projectchain/output/3dhub_CHAIN_thumbnail.jpg',quality=94); im.resize((432,768)).save('/home/user/projectchain/qc/thumb.jpg')
