// The A5 poster for the billing counter. The QR code is made here from "website" in shop.json.

import qrcode from 'qrcode-generator';
import { esc, websiteText } from './page.js';

export const POSTER_TEXT = [
  'Scan to see our licence and medicine stock',
  'हमारा लाइसेंस और दवाओं का स्टॉक देखने के लिए स्कैन करें',
];

export function qrSvg(text) {
  const qr = qrcode(0, 'Q'); // Q level still scans when about 25% is dirty or scratched
  qr.addData(text);
  qr.make();
  const n = qr.getModuleCount();
  let d = '';
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      if (!qr.isDark(y, x)) continue;
      let w = 1;
      while (x + w < n && qr.isDark(y, x + w)) w++;
      d += `M${x + 4} ${y + 4}h${w}v1h-${w}z`;
      x += w;
    }
  }
  const size = n + 8; // 4 empty squares on each side, needed by scanners
  return `<svg class="qr" viewBox="0 0 ${size} ${size}" shape-rendering="crispEdges" role="img" aria-label="QR code for ${esc(text)}"><rect width="${size}" height="${size}" fill="#fff"/><path d="${d}" fill="#000"/></svg>`;
}

export function poster(shop, { css }) {
  const address = websiteText(shop.website);
  const long = Math.max(...shop.name.map((n) => n.length));
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>${esc(shop.name[0])} | Counter poster, A5</title>
<style>
${css}
</style>
</head>
<body>
<div class="help">
<button type="button" onclick="print()">Print this poster</button>
<p>Choose paper size A5, margins "None" and scale 100%. Then scan the printed code once with your phone to check it.</p>
</div>
<main class="sheet">
<header>
<h1${long > 22 ? ' class="long"' : ''}>${esc(shop.name[0])}${shop.name[0] === shop.name[1] ? '' : `<span lang="hi">${esc(shop.name[1])}</span>`}</h1>
</header>
<div class="code">${qrSvg(shop.website)}</div>
<div class="say">
<p lang="hi">${esc(POSTER_TEXT[1])}</p>
<p>${esc(POSTER_TEXT[0])}</p>
</div>
<p class="web${address.length > 30 ? ' small' : ''}">${esc(address).replace(/([./-])/g, '$1<wbr>')}</p>
${shop.demo ? '<p class="sample">Sample poster, demo details</p>' : ''}
</main>
</body>
</html>
`;
}
