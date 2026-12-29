import sys,glob
from PIL import Image,ImageDraw
P='/home/user/projectchain/renders/frames/probe_'; R=[]
for s in sys.argv[2:]:
    for f in sorted(glob.glob(P+s+'/*.jpg')): R.append((s,Image.open(f).convert('RGB')))
w,h=R[0][1].size; n=min(6,len(R)); W=Image.new('RGB',(n*w,((len(R)-1)//n+1)*h))
for i,(s,im) in enumerate(R): ImageDraw.Draw(im).text((4,4),s,fill=(255,255,0)); W.paste(im,((i%n)*w,(i//n)*h))
W.save('/home/user/projectchain/qc/'+sys.argv[1]+'.jpg',quality=88); print(W.size)
