"""Part 4 thumbnail: truck in the fog + shocked driver + big words"""
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
P='/home/user/projectfog/'; W,H=1080,1920; FT='/home/user/projectpedal/assets/font/Nunito_900Black.ttf'; pct=sys.argv[1] if len(sys.argv)>1 else '100'
bg=Image.open(P+'thumb/bg_%s.jpg'%pct).convert('RGB').resize((W,H),Image.LANCZOS); fa=Image.open(P+'thumb/face_%s.png'%pct).convert('RGBA').resize((W,H),Image.LANCZOS)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# --- background: deep blue fog, hot red lamps
b=np.asarray(bg).astype(np.float32)/255; l=b.mean(-1,keepdims=True); red=np.clip((b[...,:1]-b[...,2:3])*3.0,0,1); cold=np.clip((b-.16)*1.35,0,1)**1.25*np.array([.56,.92,1.08]); hot=np.clip((b-.10)*1.45,0,1)*np.array([1.18,.80,.72]); b=cold*(1-red)+hot*red
b*=(1-.55*np.clip((yy-H*.52)/(H*.35),0,1))[...,None]; b*=(1-.45*np.clip(1-yy/(H*.20),0,1))[...,None]
r=np.hypot((xx-W*.52)/W,(yy-H*.42)/H*1.3); b+=np.exp(-(r/.33)**2)[...,None]*np.array([.36,.05,.03])*.55       # red haze behind the head
wh=np.clip((l[...,0]-.62)/.15,0,1)*(np.abs(yy-H*.43)<H*.05); g_=b.max(-1,keepdims=True); b=b*(1-wh[...,None]*(red<.45))+g_*np.array([1,.97,.93])*(wh[...,None]*(red<.45))
sx=xx-(yy-810)*.12; rs=((sx>401)&(sx<471))|((sx>546)&(sx<621)); by=868-(xx-130)*.150; bar=rs&(np.abs(yy-by+2)<19)
bm=np.asarray(Image.fromarray((bar*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255; b=b*(1-bm)+np.clip(.55+.45*g_,0,1)*np.array([.97,.36,.29])*bm
bg=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8))
# --- driver
k=1.0; fw,fh=int(W*k),int(H*k); fa=fa.resize((fw,fh),Image.LANCZOS); ox,oy=0,int(H*.142)
q=np.asarray(fa.convert('RGB')).astype(np.float32)/255; a0=np.asarray(fa.getchannel('A')).astype(np.float32)/255; Y=yy+oy
sat=q.max(-1)-q.min(-1); inn=np.asarray(Image.fromarray((a0*255).astype(np.uint8)).resize((W//4,H//4)).filter(ImageFilter.MinFilter(25)).filter(ImageFilter.GaussianBlur(4)).resize((W,H))).astype(np.float32)/255
rim=(1-np.clip(inn*1.4,0,1))*(1-np.clip((sat-.10)/.22,0,1))*np.clip((1330-Y)/60,0,1); rim=np.asarray(Image.fromarray((np.clip(rim,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255
q*=(1-.78*rim)[...,None]; q*=np.where((Y>780)[...,None],np.array([1.10,1.0,.90]),1.0); dk=np.clip((.05-q.max(-1))/.05,0,1)*(np.abs(xx-500)<95)*(np.abs(Y-1433)<32)*a0; q+=dk[...,None]*np.array([.13,.02,.02])
fa=Image.merge('RGBA',[*Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8)).split(),fa.getchannel('A')])
rgb=ImageEnhance.Contrast(ImageEnhance.Color(fa.convert('RGB')).enhance(1.12)).enhance(1.10).filter(ImageFilter.UnsharpMask(3,70,2)); al=fa.getchannel('A'); L=Image.new('RGBA',(W,H),(0,0,0,0)); fc=rgb.convert('RGBA'); fc.putalpha(al); L.paste(fc,(ox,oy)); A=L.getchannel('A')
def glow(mask,rad,col,st):
    m=mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(rad)); m=np.asarray(m).astype(np.float32)/255*st; return m[...,None]*np.array(col)
b=np.asarray(bg).astype(np.float32)/255; sh=np.asarray(A.filter(ImageFilter.GaussianBlur(60))).astype(np.float32)/255; b*=(1-.55*sh)[...,None]; b=1-(1-b)*(1-np.clip(glow(A,16,(1,.16,.08),.75),0,1)); im=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)); im.paste(L.convert('RGB'),(0,0),A)
b=np.asarray(im).astype(np.float32)/255; b*=(1-.80*np.clip((yy-H*.78)/(H*.18),0,1)**1.2)[...,None]; im=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8))
# --- words
def word(s,cx,cy,size,top,bot,rot=0,maxw=980,st=.085,glowc=None):
    f=ImageFont.truetype(FT,size)
    while f.getlength(s)>maxw: size-=4; f=ImageFont.truetype(FT,size)
    g=Image.new('L',(W*2,size*3),0); ImageDraw.Draw(g).text((W,size*1.5),s,font=f,fill=255,anchor='mm'); o=Image.new('L',g.size,0); ImageDraw.Draw(o).text((W,size*1.5),s,font=f,fill=255,anchor='mm',stroke_width=int(size*st))
    y=np.linspace(0,1,g.height)[:,None]; t=np.clip((y-.36)/.28,0,1)[...,None]; grad=np.array(top)*(1-t)+np.array(bot)*t; fill=Image.fromarray(np.broadcast_to(grad,(g.height,g.width,3)).astype(np.uint8))
    lay=Image.new('RGBA',g.size,(0,0,0,0)); d=int(size*.055); blk=Image.new('RGBA',g.size,(8,4,6,255))
    if glowc: gl=Image.new('RGBA',g.size,glowc+(255,)); m=o.filter(ImageFilter.GaussianBlur(size*.13)).point(lambda v:min(255,int(v*1.0))); lay.paste(gl,(0,0),m)
    for i in range(d,-1,-1): lay.paste(blk,(0,i),o)
    lay.paste(fill,(0,0),g); lay=lay.rotate(rot,resample=Image.BICUBIC,center=(W,size*1.5)); im.paste(lay,(int(cx-W),int(cy-size*1.5)),lay)
word('HIGH BEAM?',W/2,345,215,(255,255,255),(208,222,240),3,glowc=(0,0,0))
word('RAASTA GAYAB!',W/2,1605,205,(255,238,60),(255,150,0),3,maxw=1010,glowc=(190,10,0))
im.save(P+'thumb/new.jpg',quality=95); im.resize((540,960),Image.LANCZOS).save(P+'qc/thumb.jpg',quality=92)
