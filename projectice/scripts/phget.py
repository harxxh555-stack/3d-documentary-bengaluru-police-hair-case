import json,urllib.request as U,os
R='/home/user/assets_src/polyhaven/'
def G(u): return U.urlopen(U.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read()
def J(u): return json.loads(G(u))
for s in ('snow_02','snow_field_aerial','asphalt_snow'):
    f=J('https://api.polyhaven.com/files/'+s); d=R+'textures/'+s; os.makedirs(d,exist_ok=True)
    for k,n in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough'),('Displacement','disp')):
        if k in f: p='%s/%s_%s.jpg'%(d,s,n); open(p,'wb').write(G(f[k]['2k']['jpg']['url'])); print(p,os.path.getsize(p))
for s in ('snow_field_2_puresky',):
    f=J('https://api.polyhaven.com/files/'+s); p=R+'hdris/'+s+'.hdr'; os.makedirs(R+'hdris',exist_ok=True); open(p,'wb').write(G(f['hdri']['2k']['hdr']['url'])); print(p,os.path.getsize(p))
