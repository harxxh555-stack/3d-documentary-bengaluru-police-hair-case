"""Download CC0 Poly Haven textures (2k jpg) and models (1k gltf) into assets_src/polyhaven, same layout as existing assets."""
import json, os, sys, urllib.request
_op = urllib.request.build_opener(); _op.addheaders = [('User-Agent', 'asset-fetch/1.0')]; urllib.request.install_opener(_op)
PH = '/home/user/assets_src/polyhaven/'
def get(url, dst):
    if os.path.exists(dst): return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    urllib.request.urlretrieve(url, dst)
def files(slug):
    return json.load(urllib.request.urlopen('https://api.polyhaven.com/files/' + slug))
def texture(slug, res='2k'):
    d = files(slug)
    for key, suf in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough'), ('arm', 'arm'), ('AO', 'ao'), ('Displacement', 'disp')):
        if key in d and res in d[key]:
            get(d[key][res]['jpg']['url'], PH + 'textures/%s/%s_%s.jpg' % (slug, slug, suf))
    print('tex', slug)
def model(slug, res='1k'):
    g = files(slug)['gltf'][res]['gltf']
    get(g['url'], PH + 'models/%s/%s.gltf' % (slug, slug))
    for rel, v in g.get('include', {}).items():
        get(v['url'], PH + 'models/%s/%s' % (slug, rel))
    print('model', slug)
if __name__ == '__main__':
    kind = sys.argv[1]
    for s in sys.argv[2:]:
        (texture if kind == 't' else model)(s)
