from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
T='/home/user/projectkbc/assets/tex/'
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FB='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
def f(s,b=F): return ImageFont.truetype(b,s)
def ctext(d,xy,t,fn,fill,stroke=0,sf=(0,0,0)):
    d.text(xy,t,font=fn,fill=fill,anchor='mm',stroke_width=stroke,stroke_fill=sf)
def grad(w,h,c0,c1):
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/(h-1); d.line([(0,y),(w,y)],fill=tuple(int(c0[i]+(c1[i]-c0[i])*t) for i in range(3)))
    return im
def logo(sz=1024):
    im=Image.new('RGBA',(sz,sz),(0,0,0,0)); d=ImageDraw.Draw(im); c=sz//2
    for r,col in ((0.49,(240,190,60)),(0.46,(20,30,90)),(0.43,(40,90,200)),(0.40,(10,20,70))):
        d.ellipse([c-sz*r,c-sz*r,c+sz*r,c+sz*r],fill=col)
    for i in range(24):
        a=i*math.pi/12; d.line([(c+math.cos(a)*sz*0.2,c+math.sin(a)*sz*0.2),(c+math.cos(a)*sz*0.39,c+math.sin(a)*sz*0.39)],fill=(70,140,255),width=6)
    d.ellipse([c-sz*0.22,c-sz*0.22,c+sz*0.22,c+sz*0.22],fill=(15,25,80),outline=(240,190,60),width=8)
    ctext(d,(c,c-sz*0.05),'3DHUB',f(int(sz*0.12)),(255,215,90),4,(60,30,0))
    ctext(d,(c,c+sz*0.08),'QUIZ',f(int(sz*0.10)),(255,255,255),3,(0,0,0))
    return im
logo().save(T+'logo.png')
# big screen: 1 crore win
def screen(lines,name,w=1600,h=900,bg=((10,20,80),(5,8,35)),hi=(255,210,70)):
    im=grad(w,h,*bg); d=ImageDraw.Draw(im)
    for i in range(0,w,40): d.line([(i,0),(i,h)],fill=(20,35,110),width=1)
    lg=logo(300); im.paste(lg,(w//2-150,30),lg)
    y=h*0.55
    for t,sz,col in lines:
        ctext(d,(w//2,y),t,f(sz),col,6,(0,0,0)); y+=sz*1.15
    im.save(T+name)
screen([('₹ 1,00,00,000',200,(255,215,80)),('JEET LIYA!',110,(255,255,255))],'scr_win.png')
screen([('3DHUB QUIZ',170,(255,215,80)),('SAWAAL 16',90,(170,200,255))],'scr_idle.png')
screen([('CHEQUE',100,(170,200,255)),('₹ 1,00,00,000',190,(255,215,80))],'scr_cheque.png')
screen([('A/C CREDIT',100,(160,255,170)),('₹ 65,68,000',200,(120,255,140))],'scr_credit.png',bg=((8,45,30),(3,15,10)))
screen([('TAX',150,(255,90,80)),('₹ 34,32,000',170,(255,200,80))],'scr_tax.png',bg=((70,10,15),(20,3,5)))
# prop cheque (wide)
im=Image.new('RGB',(2000,900),(250,246,230)); d=ImageDraw.Draw(im)
d.rectangle([20,20,1980,880],outline=(40,60,140),width=14)
for i in range(0,2000,8): d.line([(i,0),(i+400,900)],fill=(242,238,220))
d.rectangle([20,20,1980,880],outline=(40,60,140),width=14)
ctext(d,(1000,110),'3DHUB QUIZ  •  PROP CHEQUE',f(70),(40,60,140))
d.text((80,260),'Pay: WINNER',font=f(80,FB),fill=(30,30,30)); d.line([(80,360),(1250,360)],fill=(60,60,60),width=4)
d.text((80,420),'Ek Crore Rupaye Only',font=f(78,FB),fill=(30,30,30)); d.line([(80,520),(1250,520)],fill=(60,60,60),width=4)
d.rectangle([1300,240,1920,420],outline=(30,30,30),width=6); ctext(d,(1610,330),'₹ 1,00,00,000',f(80),(20,20,20))
ctext(d,(1000,760),'NOT A REAL CHEQUE',f(46,FB),(170,40,40))
im.save(T+'cheque.png')
# strap for bundles
im=Image.new('RGB',(512,128),(235,225,190)); d=ImageDraw.Draw(im); ctext(d,(256,64),'₹1 LAKH • PROP',f(52),(120,40,30)); im.save(T+'strap.png')
# vault sign
im=grad(1600,400,(30,30,35),(12,12,15)); d=ImageDraw.Draw(im)
d.rectangle([10,10,1590,390],outline=(255,190,60),width=12)
ctext(d,(800,200),'SARKARI TIJORI 🏛'.replace(' 🏛',''),f(170),(255,200,70),5,(0,0,0)); im.save(T+'vault_sign.png')
# LED wall pattern
w,h=1024,512; im=Image.new('RGB',(w,h),(2,6,25)); d=ImageDraw.Draw(im); random.seed(3)
for i in range(70):
    x=random.randint(0,w); d.line([(x,0),(x+random.randint(-200,200),h)],fill=(20,70,200),width=random.choice([2,3,5]))
for i in range(12):
    y=random.randint(0,h); d.line([(0,y),(w,y)],fill=(30,120,255),width=2)
im=im.filter(ImageFilter.GaussianBlur(1.5)); im.save(T+'ledwall.png')
# floor: dark blue with grid + sparkles
w=2048; im=Image.new('RGB',(w,w),(4,8,30)); d=ImageDraw.Draw(im); c=w//2
for r in range(60,c,70): d.ellipse([c-r,c-r,c+r,c+r],outline=(15,40,120),width=3)
for i in range(36):
    a=i*math.pi/18; d.line([(c,c),(c+math.cos(a)*c,c+math.sin(a)*c)],fill=(12,30,95),width=3)
for i in range(4000):
    x,y=random.randint(0,w-1),random.randint(0,w-1); v=random.randint(40,160); d.point((x,y),fill=(v//3,v//2,v))
im.save(T+'floor.png')
print('ok')
