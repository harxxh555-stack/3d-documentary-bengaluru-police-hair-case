"""cast texture 'maa': the housewife (Rocketbox Female_Adult_09, MIT) in a rani-pink cardigan-kurti with a marigold inner layer; originals untouched"""
import numpy as np, os, shutil
from PIL import Image
import colorsys
T='/home/user/project/v2/assets/characters/'; S=T+'lady/'; D=T+'maa/'; os.makedirs(D,exist_ok=True)
for f in os.listdir(S):
    if f!='body_color.png': shutil.copy(S+f,D+f)
im=Image.open(S+'body_color.png').convert('RGBA'); a=np.asarray(im).astype(np.float32)/255; r,g,b=a[...,0],a[...,1],a[...,2]; H,W=r.shape
mx,mn=a[...,:3].max(-1),a[...,:3].min(-1); d=mx-mn+1e-6; h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; sat=d/(mx+1e-6)
skin=(h<27)&(sat>.42)&(mx>.35)
from scipy.ndimage import binary_opening,binary_dilation,gaussian_filter
skin=binary_dilation(binary_opening(skin,iterations=2),iterations=4)
yy,xx=np.mgrid[0:H,0:W]/float(H); khaki=(~skin)&(h>28)&(h<62)&(sat>.18)&(mx>.10)
inner=khaki&(mx>.60)                                            # light inner layer / collar
legs=(yy>.52)&((xx<.31)|(xx>.69)); shoes=(yy<.30)&((xx<.34)|(xx>.66))
lum=np.clip(mx/.48,.25,1.5)[...,None]; out=a.copy()
def put(m,col): mm=gaussian_filter(m.astype(np.float32),1.0)[...,None]; out[...,:3]=out[...,:3]*(1-mm)+np.clip(np.array(col)*lum,0,1)*mm
put(khaki&~inner&~legs&~shoes,(.62,.055,.235)); put(inner&~shoes,(.60,.36,.05)); put(khaki&legs,(.30,.10,.16)); put(khaki&shoes,(.24,.12,.08))
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(D+'body_color.png'); Image.fromarray((np.clip(out[...,:3],0,1)*255).astype(np.uint8)).resize((700,700)).save('/home/user/projectcooker/qc/tex2.jpg'); print('ok')
# darker hair
im=Image.open(S+'head_color.png'); mode=im.mode; a=np.asarray(im.convert('RGBA')).astype(np.float32)/255; mx=a[...,:3].max(-1); H,W=mx.shape; yy,xx=np.mgrid[0:H,0:W]/float(H)
from PIL import ImageDraw as ID_
fp=Image.new('L',(600,600),0); ID_.Draw(fp).polygon([(300,82),(386,86),(400,130),(416,184),(470,186),(488,250),(505,290),(600,262),(600,410),(0,410),(0,250),(95,290),(112,250),(130,186),(184,186),(203,130),(214,92)],fill=255)
face=np.asarray(fp.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
dark=np.clip((.52-gaussian_filter(mx,3))/.10,0,1)
m=gaussian_filter((np.where(yy<.50,(1-face)*np.maximum(dark,(yy<.13)),np.where((yy>.70)&(xx>.50),1.0,0.0))).astype(np.float32),W/600*2.0)
k=(1-.62*m)[...,None]; g=a[...,:3].mean(-1,keepdims=True); a[...,:3]=(a[...,:3]*(1-.55*m[...,None])+g*.55*m[...,None])*k
Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).convert(mode).save(D+'head_color.png'); print('hair ok')
from PIL import ImageDraw
sp=Image.open(S+'head_specular.png'); q=np.asarray(sp.convert('RGB')).astype(np.float32); mm=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize(sp.size)).astype(np.float32)/255
Image.fromarray((q*(1-.88*mm[...,None])).astype(np.uint8)).convert(sp.mode).save(D+'head_specular.png')
im=Image.open(D+'head_color.png'); d=ImageDraw.Draw(im); w=im.size[0]; c=(w*.5,w*.222); r=w*.0068; d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=(150,8,18) if im.mode=='RGB' else (150,8,18,255)); im.save(D+'head_color.png'); print('bindi')
Image.fromarray((np.clip(m*1.15,0,1)*255).astype(np.uint8)).save('/home/user/projectcooker/assets/hair.png')
o=Image.open(S+'opacity_color.png').convert('RGBA'); q=np.asarray(o).astype(np.float32); g=q[...,:3].mean(-1,keepdims=True); q[...,:3]=(q[...,:3]*.4+g*.6)*.34; Image.fromarray(q.astype(np.uint8)).save(D+'opacity_color.png'); print('cards',o.size)
