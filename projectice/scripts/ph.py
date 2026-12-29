import json,urllib.request as U,sys
def J(u): return json.load(U.urlopen(U.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=30))
for t in ('models','textures','hdris'):
    a=J('https://api.polyhaven.com/assets?t='+t)
    k=[(s,v.get('polycount')) for s,v in a.items() if any(q in s or q in ' '.join(v.get('tags',[])+v.get('categories',[])).lower() for q in (('fir','pine','conifer','snow','spruce') if t=='models' else ('snow','frost','ice') if t=='textures' else ('snow',)))]
    print(t,k)
def size(s):
    f=J('https://api.polyhaven.com/files/'+s)
    for r in ('1k','2k'):
        g=f.get('gltf',{}).get(r)
        if g: x=g['gltf']; print(s,r,round((x['size']+sum(i['size'] for i in x['include'].values()))/1e6,1),'MB',len(x['include']))
for s in ('fir_tree_01','pine_tree_01','fir_sapling_medium','fir_sapling','pine_sapling_medium','pine_sapling_small'):
    try: size(s)
    except Exception as e: print(s,e)
