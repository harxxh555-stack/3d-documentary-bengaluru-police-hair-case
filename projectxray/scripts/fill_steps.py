"""frames/<SHOT>_s2/0001.. (source frames 1,3,5,..) -> frames/<SHOT>/0001..N.
mode 'blend' (default): cross-fade in-betweens.  mode 'mi': ffmpeg motion-compensated interpolation (fast camera moves)."""
import sys, os, subprocess, shutil, glob
from PIL import Image
FR = '/home/user/projectxray/renders/frames/'
shot, n = sys.argv[1], int(sys.argv[2]); mode = sys.argv[3] if len(sys.argv) > 3 else 'blend'
src = FR + shot + '_s2/'; dst = FR + shot + '/'
os.makedirs(dst, exist_ok=True)
k = len([f for f in os.listdir(src) if f.endswith('.jpg')])
if mode == 'mi':
    tmp = FR + shot + '_mi/'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '15', '-i', src + '%04d.jpg',
                    '-vf', 'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1',
                    '-q:v', '2', '-start_number', '1', tmp + '%04d.jpg'], check=True)
    got = sorted(glob.glob(tmp + '*.jpg'))
    for f in range(1, n + 1):
        shutil.copy(got[min(f - 1, len(got) - 1)], dst + '%04d.jpg' % f)
    shutil.rmtree(tmp)
else:
    for f in range(1, n + 1):
        a = (f - 1) / 2.0
        i0 = min(k - 1, int(a)); i1 = min(k - 1, i0 + 1); w = a - int(a)
        im0 = Image.open(src + '%04d.jpg' % (i0 + 1))
        im = im0 if w == 0 or i0 == i1 else Image.blend(im0, Image.open(src + '%04d.jpg' % (i1 + 1)), w)
        im.save(dst + '%04d.jpg' % f, quality=95)
print(shot, k, '->', n, mode)
