"""India map (Survey of India boundary, datameet MIT) with West Bengal highlighted + Asansol pin -> 2 PNG layers at 1080 wide."""
import json, shapefile, math
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1300
g = json.load(open('/home/user/datameet/maps/Country/india-soi.geojson'))
def rings(geom):
    if geom['type'] == 'Polygon': return [geom['coordinates'][0]]
    return [p[0] for p in geom['coordinates']]
india = [r for f in g['features'] for r in rings(f['geometry'])]
sr = shapefile.Reader('/home/user/datameet/maps/States/Admin2')
wb = []; states = []
for s, rec in zip(sr.shapes(), sr.records()):
    pts = s.points; parts = list(s.parts) + [len(pts)]
    rr = [pts[parts[i]:parts[i + 1]] for i in range(len(parts) - 1)]
    states += rr
    if rec[0] == 'West Bengal': wb += rr
LON0, LON1, LAT0, LAT1 = 67.5, 98.0, 6.0, 37.5
def proj(lon, lat):
    k = W / (LON1 - LON0) * 0.98
    return (W * 0.01 + (lon - LON0) * k, 40 + (LAT1 - lat) * k * 1.08)
def draw(polys, fill, outline, width, im):
    d = ImageDraw.Draw(im)
    for r in polys:
        if len(r) > 2: d.polygon([proj(*p) for p in r], fill=fill, outline=outline, width=width)
base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
draw(india, (34, 38, 44, 255), None, 0, base)
d = ImageDraw.Draw(base)
for r in states:
    d.line([proj(*p) for p in r] + [proj(*r[0])], fill=(70, 76, 86, 255), width=2)
for r in india:
    d.line([proj(*p) for p in r] + [proj(*r[0])], fill=(190, 200, 215, 255), width=3)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
draw(wb, (255, 140, 30, 255), None, 0, glow)
glow = glow.filter(ImageFilter.GaussianBlur(10))
hl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(wb, (255, 150, 40, 235), (255, 230, 170, 255), 3, hl)
wbl = Image.alpha_composite(glow, hl)
base.save('/home/user/projectcoal/renders/2d/india.png'); wbl.save('/home/user/projectcoal/renders/2d/wb.png')
print('asansol px', proj(86.98, 23.68), 'kolkata', proj(88.36, 22.57))
