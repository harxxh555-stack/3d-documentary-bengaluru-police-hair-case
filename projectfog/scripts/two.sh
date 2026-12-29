#!/bin/bash
# two.sh H SHOT...: test pictures in two rows -> qc/a.jpg
cd /home/user/projectfog/scripts; python3 -I shw.py $1 "${@:2}" >/dev/null; python3 -I -c "
from PIL import Image
im=Image.open('../qc/pr.jpg'); w,h=im.size; c=$1*9//16+6; n=w//c; k=n//2+n%2; W=Image.new('RGB',(c*k,h*2+8)); W.paste(im.crop((0,0,c*k,h)),(0,0)); W.paste(im.crop((c*k,0,w,h)),(0,h+8)); W.save('../qc/a.jpg',quality=90)"
