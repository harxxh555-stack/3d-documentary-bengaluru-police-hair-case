from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
P='/home/user/projectfail/'; W,H=1080,1920; F='/home/user/projectpedal/assets/font/Nunito_900Black.ttf'
im=Image.open(P+'renders/frames/TH/0001.jpg').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)); im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.08)
def t(s,y,size,fill,rot=0):
    f=ImageFont.truetype(F,size)
    while f.getlength(s)>W-110: size-=4; f=ImageFont.truetype(F,size)
    g=Image.new('RGBA',(W,size*3),(0,0,0,0)); ImageDraw.Draw(g).text((W/2,size*1.5),s,font=f,fill=fill,anchor='mm',stroke_width=int(size*.1),stroke_fill=(0,0,0,255)); g=g.rotate(rot,resample=Image.BICUBIC); im.paste(g,(0,y-g.height//2),g)
t('HANDBRAKE KHEENCHA?',400,150,(255,255,255,255),3); t('GHOOM GAYI!',560,190,(255,222,0,255),3)
im.save(P+'output/3dhub_BRAKEFAIL_thumbnail.jpg',quality=94); im.resize((540,960)).save(P+'qc/thumb.jpg')
