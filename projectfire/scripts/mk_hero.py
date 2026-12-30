"""hero of the BUILDING FIRE reel: Microsoft Rocketbox Male_Adult_08 (MIT licence), own colours for shirt and jeans"""
import os, json, numpy as np
from PIL import Image, ImageFilter
S = '/home/user/assets_src/rocketbox/Assets/Avatars/Adults/Male_Adult_08/Textures/m014_'; D = '/home/user/project/v2/assets/characters/hero08/'; os.makedirs(D, exist_ok=True)
for n in ('body_normal', 'body_specular', 'head_color', 'head_normal', 'head_specular', 'opacity_color'): Image.open(S + n + '.tga').save(D + n + '.png')
a = np.asarray(Image.open(S + 'body_color.tga').convert('RGB'), np.float32) / 255; H, W = a.shape[:2]; l = a.mean(-1); yy, xx = np.mgrid[0:H, 0:W]; u, v = xx / W, yy / H
soft = lambda m: np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
jean = ((u < .305) | (u > .695)) & (v < .465) & (l < .42); shirt = (a[..., 2] > a[..., 0] * 1.10) & (l > .25) & ~jean
sh = soft(shirt.astype(float)); je = soft(jean.astype(float)); k = (l / np.median(l[shirt]))[..., None]; kj = (l / np.median(l[jean & (l > .04)]))[..., None]
y = np.clip(np.array([.98, .66, .035]) * k ** 1.35, 0, 1); j = np.clip(np.array([.17, .28, .47]) * np.clip(kj, .3, 2) ** 1.2, 0, 1)
o = a * (1 - sh) + y * sh; o = o * (1 - je) + j * je; hand = soft(((v > .735) & ((u < .27) | (u > .73)) & (a[..., 0] > a[..., 2] * 1.12) & (l > .22)).astype(float)); o = o * (1 - hand) + o * np.array([.98, .92, .86]) * hand; Image.fromarray((np.clip(o, 0, 1) * 255).astype('uint8')).save(D + 'body_color.png'); hd = np.asarray(Image.open(D + 'head_color.png').convert('RGB'), np.float32) / 255; w = np.clip((.60 - np.mgrid[0:hd.shape[0], 0:hd.shape[1]][0] / hd.shape[0]) / .01, 0, 1)[..., None] + 0; hd = hd * (1 - w) + hd * np.array([.97, .885, .80]) * w; Image.fromarray((np.clip(hd, 0, 1) * 255).astype('uint8')).save(D + 'head_color.png'); json.dump({'src': 'Adults/Male_Adult_08', 'code': 'm014', 'licence': 'Microsoft Rocketbox, MIT License'}, open(D + 'source.json', 'w'))
# pale scalp showing between the hair -> same dark brown as the hair
from PIL import ImageDraw
hw = Image.open(D + 'head_color.png').convert('RGB'); n = hw.size[0]; k_ = n / 700; mk = Image.new('L', hw.size, 0); dr = ImageDraw.Draw(mk); L_ = [(0, 0), (352, 0), (345, 60), (318, 92), (238, 90), (212, 112), (204, 175), (130, 205), (110, 235), (0, 235)]; [dr.polygon([((x if not s_ else 700 - x) * k_, y * k_) for x, y in L_], fill=255) for s_ in (0, 1)]
m_ = np.asarray(mk.filter(ImageFilter.GaussianBlur(9 * k_)), np.float32)[..., None] / 255; h_ = np.asarray(hw, np.float32) / 255; lh = h_.mean(-1, keepdims=True); ln_ = np.where(lh > .20, .20 + (lh - .20) * .38, lh); dk = np.clip(ln_ * np.array([1.28, .96, .76]), 0, 1); h_ = h_ * (1 - m_) + dk * m_; hw = Image.fromarray((h_ * 255).astype('uint8')); hw.save(D + 'head_color.png'); hw.resize((700, 700)).save('/home/user/projectfire/qc/t08h.jpg')
Image.open(D + 'body_color.png').resize((700, 700)).save('/home/user/projectfire/qc/t08b.jpg'); print('ok')
