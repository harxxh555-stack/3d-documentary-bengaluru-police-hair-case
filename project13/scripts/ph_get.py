"""Download Poly Haven (CC0) assets: models as glTF 1k/2k, HDRIs as .hdr 2k, textures as jpg maps 2k.
usage: python3 ph_get.py model NAME [res] | hdri NAME [res] | tex NAME [res]"""
import sys, os, json, urllib.request
_op = urllib.request.build_opener(); _op.addheaders = [('User-Agent', 'Mozilla/5.0 (X11; Linux x86_64) asset-fetch')]; urllib.request.install_opener(_op)
ROOT = '/home/user/assets_src/polyhaven/'


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    urllib.request.urlretrieve(url, path)


def files(name):
    return json.load(urllib.request.urlopen('https://api.polyhaven.com/files/' + name))


def model(name, res='1k'):
    d = files(name)['gltf'][res]['gltf']
    base = ROOT + 'models/' + name + '/'
    get(d['url'], base + name + '.gltf')
    for rel, v in d['include'].items():
        get(v['url'], base + rel)
    return base + name + '.gltf'


def hdri(name, res='2k'):
    d = files(name)['hdri'][res]['hdr']
    p = ROOT + 'hdris/' + name + '_' + res + '.hdr'
    get(d['url'], p)
    return p


def tex(name, res='2k'):
    f = files(name)
    out = {}
    for key, kind in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough'), ('arm', 'arm'), ('Displacement', 'disp'), ('AO', 'ao'), ('Metal', 'metal')):
        if key in f and res in f[key]:
            fmt = 'jpg' if 'jpg' in f[key][res] else list(f[key][res])[0]
            p = ROOT + 'textures/%s/%s_%s.%s' % (name, name, kind, fmt)
            get(f[key][res][fmt]['url'], p)
            out[kind] = p
    return out


if __name__ == '__main__':
    kind, names = sys.argv[1], sys.argv[2].split(',')
    res = sys.argv[3] if len(sys.argv) > 3 else None
    for n in names:
        try:
            r = {'model': model, 'hdri': hdri, 'tex': tex}[kind](n, res) if res else {'model': model, 'hdri': hdri, 'tex': tex}[kind](n)
            print('ok', n)
        except Exception as e:
            print('FAIL', n, e)
