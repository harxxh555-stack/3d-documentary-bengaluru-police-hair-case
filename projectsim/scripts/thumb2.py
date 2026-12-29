"""SIM thumbnail: frozen error screen, shocked face, big words"""
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
P='/home/user/projectsim/'; W,H=1080,1920
src=open('/home/user/projectfog/scripts/thumb2.py').read(); FT='/home/user/projectpedal/assets/font/Nunito_900Black.ttf'
im=Image.open(sys.argv[1]).convert('RGB').resize((W,H),Image.LANCZOS); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); b=np.asarray(im).astype(np.float32)/255
b=np.clip((b-.02)*1.16,0,1); b=b*b*(3-2*b)*.4+b*.6; l=b.mean(-1,keepdims=True); b=np.clip(l+(b-l)*1.22,0,1); m=np.clip((H*.52-yy)/60,0,1)[...,None]*np.clip((b[...,0]-b[...,1])*3-.6,0,1)[...,None]; b=b*(1-.55*m)+np.clip(l*np.array([1.32,.92,.76]),0,1)*.55*m
glow=np.clip((b[...,0]-b[...,1])*1.8-.75,0,1)*(yy>H*.56)*(xx>W*.40)*(xx<W*.76); g=np.asarray(Image.fromarray((glow*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(34))).astype(np.float32)/255; b=1-(1-b)*(1-np.clip(g[...,None]*np.array([1.0,.10,.05])*.55,0,1))
b*=(1-.45*np.clip(1-yy/(H*.26),0,1)**.8)[...,None]; b*=(1-.6*np.clip((yy-H*.80)/(H*.17),0,1)**1.2)[...,None]
im=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2,50,2)); i=src.index('def word('); j=src.index("word('HIGH BEAM?'"); exec(src[i:j])
word('1 JAN SE',W/2,215,190,(255,255,255),(190,222,250),2,glowc=(0,0,0))
word('BINA SIM BAND?',W/2,415,200,(255,238,60),(255,150,0),-2,maxw=1010,glowc=(190,10,0))
im.save(P+'output/3dhub_SIM_thumbnail.jpg',quality=95); im.resize((540,960),Image.LANCZOS).save(P+'qc/thumb.jpg',quality=92)
