"""shw.py H px SHOT... : contact strip of the latest probes"""
import glob,sys; from PIL import Image
h=int(sys.argv[1]); fs=[f for s in sys.argv[2:] for f in sorted(glob.glob('/home/user/projectgeyser/renders/t/probe_%s/*.jpg'%s))]; w=h*9//16; im=[Image.open(f).resize((w,h)) for f in fs]; W=Image.new('RGB',((w+6)*len(im),h),(255,0,200)); [W.paste(i,(k*(w+6),0)) for k,i in enumerate(im)]; W.save('/home/user/projectgeyser/qc/pr.jpg',quality=90); print(len(im),W.size)
