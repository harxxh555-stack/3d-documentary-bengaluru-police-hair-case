"""Part 5 thumbnail: the Maybach slides at you, the ice cracks under its wheel, big words"""
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
P='/home/user/projectice/'; W,H=1080,1920; pct=sys.argv[1] if len(sys.argv)>1 else '100'
src=open('/home/user/projectfog/scripts/thumb2.py').read(); FT='/home/user/projectpedal/assets/font/Nunito_900Black.ttf'
im=Image.open(P+'thumb/bg_%s.jpg'%pct).convert('RGB').resize((W,H),Image.LANCZOS); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); b=np.asarray(im).astype(np.float32)/255
b=np.clip((b-.03)*1.10,0,1); b=b*b*(3-2*b)*.45+b*.55; l=b.mean(-1,keepdims=True); b=np.clip(l+(b-l)*1.22,0,1)
glow=np.clip((b[...,2]-b[...,0])*2-.75,0,1)*(yy>H*.52); g=np.asarray(Image.fromarray((glow*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22))).astype(np.float32)/255; b=1-(1-b)*(1-np.clip(g[...,None]*np.array([.10,.55,.95])*.9,0,1))       # light bleeding out of the cracks
sky=np.clip(1-yy/(H*.36),0,1)**.8; b*=(1-.55*sky)[...,None]*np.array([.85,.95,1.06])**sky[...,None]
b*=(1-.72*np.clip((yy-H*.76)/(H*.17),0,1)**1.2)[...,None]; r=np.hypot((xx-W/2)/W,(yy-H*.5)/H); b*=(1-.35*np.clip(r-.42,0,1)*2)[...,None]
im=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2,50,2)); i=src.index('def word('); j=src.index("word('HIGH BEAM?'"); exec(src[i:j])
word('BRAKE MAARA?',W/2,330,215,(255,255,255),(190,222,250),3,glowc=(0,0,0))
word('RUKI HI NAHI!',W/2,1610,215,(255,238,60),(255,150,0),3,maxw=1010,glowc=(190,10,0))
im.save(P+'thumb/new.jpg',quality=95); im.resize((540,960),Image.LANCZOS).save(P+'qc/thumb.jpg',quality=92)
