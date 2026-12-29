from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
P='/home/user/projectpedal/'; W,H=1080,1920; F=P+'assets/font/Nunito_900Black.ttf'
a=Image.open(P+'renders/frames/P10/0020.jpg').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,90,2)); b=Image.open(P+'renders/sr/P24/0030.jpg').convert('RGB').resize((W,H),Image.LANCZOS)
pop=lambda i: ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(i).enhance(1.25)).enhance(1.1)).enhance(1.12)
a=pop(a.crop((230,560,930,1290)).resize((W,1126),Image.LANCZOS)); b=pop(b.crop((130,480,1080,1405)).resize((W,1051),Image.LANCZOS))
im=Image.new('RGB',(W,H)); im.paste(a,(0,0)); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(0,1085),(W,965),(W,H),(0,H)],fill=255); L=Image.new('RGB',(W,H)); L.paste(b,(0,869)); im.paste(L,(0,0),m)
d=ImageDraw.Draw(im); d.line([(-10,1086),(W+10,964)],fill=(255,214,0),width=16)
def t(s,y,size,fill,rot=0):
    f=ImageFont.truetype(F,size)
    while f.getlength(s)>W-110: size-=4; f=ImageFont.truetype(F,size)
    g=Image.new('RGBA',(W,size*3),(0,0,0,0)); ImageDraw.Draw(g).text((W/2,size*1.5),s,font=f,fill=fill,anchor='mm',stroke_width=int(size*.1),stroke_fill=(0,0,0,255))
    g=g.rotate(rot,resample=Image.BICUBIC); im.paste(g,(0,y-g.height//2),g)
t('BRAKE FAIL?',1025,170,(255,255,255,255),6.3); t('PEDAL GALAT THA!',1740,190,(255,222,0,255))
im.save(P+'output/3dhub_PEDAL_thumbnail.jpg',quality=94); im.resize((540,960)).save(P+'qc/thumb.jpg')
