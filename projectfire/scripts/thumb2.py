"""FIRE thumbnail: man leaning out of the 10th floor window, fire below, big words.   python3 thumb2.py picture"""
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
P='/home/user/projectfire/'; W,H=1080,1920; FT='/home/user/projectpedal/assets/font/Nunito_900Black.ttf'
src=open('/home/user/projectfog/scripts/thumb2.py').read()
im=Image.open(sys.argv[1]).convert('RGB').resize((W,H),Image.LANCZOS); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); b=np.asarray(im).astype(np.float32)/255
b=np.clip((b-.02)*.96,0,1); b=b*b*(3-2*b)*.4+b*.6; l=b.mean(-1,keepdims=True); b=np.clip(l+(b-l)*1.38,0,1)
b*=(1-.45*np.clip(1-yy/(H*.12),0,1))[...,None]; b*=(1-.55*np.clip((yy-H*.80)/(H*.15),0,1)**1.2)[...,None]
im=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2,60,2)); i=src.index('def word('); j=src.index("word('HIGH BEAM?'"); exec(src[i:j])
word('10TH FLOOR PAR AAG!',W/2,1440,170,(255,255,255),(200,226,250),2,maxw=1000,glowc=(0,0,0))
word('KAISE BACHOGE?',W/2,1640,205,(255,238,60),(255,140,0),-2,maxw=1020,glowc=(190,10,0))
im.save(P+'output/3dhub_BUILDINGFIRE_thumbnail.jpg',quality=95); im.resize((540,960),Image.LANCZOS).save(P+'qc/thumb.jpg',quality=92)
