import sys,os,numpy as np; from PIL import Image; from scipy.ndimage import laplace
D=sys.argv[1] if len(sys.argv)>1 else 'frames'
for x in [q for q in open("../logs/list.txt").read().split() if os.path.exists("../renders/%s/%s/%04d.jpg" % (D, q.split(":")[0], int(q.split(":")[1])))]:
    s,n=x.split(':'); n=int(n); v=[]
    for k in (n-2,n-1,n):
        a=np.asarray(Image.open('../renders/%s/%s/%04d.jpg'%(D,s,k)).convert('L').resize((648,1152))).astype(np.float32); v.append(np.abs(laplace(a))[580:].mean())
    print('%s %.2f %.2f %.2f  x%.2f%s'%(s,*v,v[2]/v[1],'  <<' if v[2]/v[1]>1.25 else ''))
