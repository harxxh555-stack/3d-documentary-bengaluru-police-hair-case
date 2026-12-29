from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
P='/home/user/projectfog/'; W,H=1080,1920; F='/home/user/projectpedal/assets/font/Nunito_900Black.ttf'
import os
sr=[P+'renders/sr/A5/0016.'+e for e in ('jpg','png')]; src=next((p for p in sr if os.path.exists(p)),P+'renders/frames/A5/0016.jpg'); print(src)
im=Image.open(src).convert('RGB'); w,h=im.size; z=1.12; cx,cy=.52*w,.48*h; im=im.crop((int(cx-w/2/z),int(cy-h/2/z),int(cx+w/2/z),int(cy+h/2/z))).resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)); im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.08)
def t(s,y,size,fill,rot=0):
    f=ImageFont.truetype(F,size)
    while f.getlength(s)>W-110: size-=4; f=ImageFont.truetype(F,size)
    g=Image.new('RGBA',(W,size*3),(0,0,0,0)); ImageDraw.Draw(g).text((W/2,size*1.5),s,font=f,fill=fill,anchor='mm',stroke_width=int(size*.1),stroke_fill=(0,0,0,255)); g=g.rotate(rot,resample=Image.BICUBIC); im.paste(g,(0,y-g.height//2),g)
t('HIGH BEAM JALAYA?',330,150,(255,255,255,255),3); t('RAASTA GAYAB!',505,200,(255,222,0,255),3)
im.save(P+'output/3dhub_FOG_thumbnail.jpg',quality=94); im.resize((540,960)).save(P+'qc/thumb.jpg')
