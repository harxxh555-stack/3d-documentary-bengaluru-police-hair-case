"""Original graphics: box sign, newspaper sheet (made-up paper), quiz-free."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, glob, os
FD=[d for d in ['/home/user/projectks/v2/assets/fonts/','/home/user/project/assets/fonts/'] if os.path.isdir(d)]
import subprocess
def ff(n):
    return subprocess.run(['bash','-c',"find /home/user /usr/share/fonts -name '%s' -not -path '*/venvs/*' 2>/dev/null | head -1"%n],capture_output=True,text=True).stdout.strip()
BL=ff('InterDisplay-Black.otf'); SB=ff('Inter-SemiBold.otf'); print(BL,SB)
T='/home/user/projectcrow/assets/tex/'
rnd=random.Random(4)
# painted sign: yellow board, red hand-painted lettering
im=Image.new('RGB',(1400,420),(238,176,28)); d=ImageDraw.Draw(im)
d.rectangle((16,16,1383,403),outline=(150,22,18),width=14)
f=ImageFont.truetype(BL,205)
d.text((712,166),'KAUWA ATM',font=f,fill=(70,10,8),anchor='mm'); d.text((700,156),'KAUWA ATM',font=f,fill=(178,24,20),anchor='mm')
d.text((700,332),'1 SIKKA  =  1 MOONGFALI',font=ImageFont.truetype(BL,86),fill=(24,48,110),anchor='mm')
px=im.load()
for _ in range(5200):   # chipped paint
    x,y=rnd.randrange(1400),rnd.randrange(420); r=rnd.choice((1,1,1,2,2,3))
    if rnd.random()<0.35: d.ellipse((x-r,y-r,x+r,y+r),fill=(132,92,52))
im.filter(ImageFilter.GaussianBlur(0.8)).save(T+'sign.png')
# newspaper
W,H=1200,1600; im=Image.new('RGB',(W,H),(214,206,186)); d=ImageDraw.Draw(im); ink=(38,36,34)
d.text((600,90),'3DHUB TIMES',font=ImageFont.truetype(BL,130),fill=ink,anchor='mm'); d.line((40,170,1160,170),fill=ink,width=6)
d.text((600,260),'KAUWA BANA CEO?',font=ImageFont.truetype(BL,112),fill=ink,anchor='mm'); d.line((40,340,1160,340),fill=ink,width=3)
d.rectangle((60,380,580,760),fill=(120,116,108)); d.ellipse((230,440,420,640),fill=(50,48,46)); d.polygon([(400,520),(500,560),(400,580)],fill=(30,30,30))
def col(x0,x1,y0,y1):
    y=y0
    while y<y1:
        x=x0; e=x1 if rnd.random()>0.12 else x0+(x1-x0)*rnd.uniform(.3,.8)
        while x<e:
            w=rnd.randint(14,64); d.rectangle((x,y,min(x+w,e),y+9),fill=(72,70,66)); x+=w+10
        y+=20
col(620,1140,390,760); [col(60+i*370,60+i*370+330,800,1560) for i in range(3)]
im.save(T+'paper.png')
