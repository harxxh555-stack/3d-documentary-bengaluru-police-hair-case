// npm run build harsh   ->   makes dist/harsh from shops/harsh

import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import subsetFont from 'subset-font';
import { loadShop, ShopError } from './lib/shop.js';
import { page, HEADINGS, websiteText } from './template/page.js';
import { poster, POSTER_TEXT } from './template/poster.js';

const HOME = path.dirname(fileURLToPath(import.meta.url));
const { resolve } = createRequire(import.meta.url);

// Keeps only the letters we use, so the font files stay very small.
async function makeFont(script, text) {
  const file = resolve(`@fontsource/baloo-2/files/baloo-2-${script}-700-normal.woff2`);
  return subsetFont(fs.readFileSync(file), text, { targetFormat: 'woff2' });
}
const face = (family, src, range) => `@font-face{font-family:${family};font-weight:700;font-display:swap;src:url(${src}) format("woff2");unicode-range:${range}}`;
const LATIN = 'U+0-2FF,U+2000-206F,U+20B9';
const HINDI = 'U+900-97F,U+200C-200D';

export async function build(slug, root = HOME) {
  const shop = loadShop(root, slug);
  const files = {};
  const add = (name, ext, data) => {
    const file = `${name}-${createHash('sha256').update(data).digest('hex').slice(0, 8)}.${ext}`;
    files[file] = data;
    return file;
  };

  // Three small font files: shop board, English headings, Hindi headings (loaded only when needed).
  const boardText = [...shop.name, ...shop.tagline].join('');
  const headText = [...Object.values(HEADINGS).flat(), ...POSTER_TEXT, ...shop.name, websiteText(shop.website)].join('');
  const isHindi = (c) => /[\u0900-\u097f]/.test(c);
  const only = (text, hindi) => [...text].filter((c) => isHindi(c) === hindi).join('') || ' ';
  const boardLatin = await makeFont('latin', only(boardText, false));
  const boardHindi = await makeFont('devanagari', only(boardText, true));
  const headLatin = await makeFont('latin', only(headText, false));
  const headHindi = await makeFont('devanagari', only(headText, true) + ' ');
  const inline = (data) => `data:font/woff2;base64,${data.toString('base64')}`;
  const boardFile = add('board', 'woff2', boardHindi);
  const headFaces = face('Head', add('head', 'woff2', headLatin), LATIN) + face('Head', add('head-hindi', 'woff2', headHindi), HINDI);
  const faces = face('Board', inline(boardLatin), LATIN) + face('Board', boardFile, HINDI) + headFaces;

  const colour = (css) => css.replaceAll('__BOARD__', shop.colour.board).replaceAll('__DEEP__', shop.colour.deep).replaceAll('__WALL__', shop.colour.wall);
  const template = (file) => fs.readFileSync(path.join(HOME, 'template', file), 'utf8');
  const small = (css) => css.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\n\s*/g, '\n').replace(/\n+/g, '\n').trim();

  // The photo is turned the right way up, made small, and its hidden location data is removed.
  let photo = null;
  if (shop.photo) {
    const { data, info } = await sharp(path.join(shop.dir, shop.photo)).rotate()
      .resize(480, 600, { fit: 'cover', position: 'top', withoutEnlargement: true })
      .jpeg({ quality: 78, mozjpeg: true })
      .toBuffer({ resolveWithObject: true });
    photo = { file: add('pharmacist', 'jpg', data), width: info.width, height: info.height };
  }

  files['index.html'] = page(shop, {
    css: faces + '\n' + small(colour(template('site.css'))),
    js: template('site.js').trim(),
    photo,
    fonts: { board: boardFile },
  });
  files['poster.html'] = poster(shop, { css: headFaces + '\n' + small(colour(template('poster.css'))) });
  files['_headers'] = [
    '/*',
    '  X-Content-Type-Options: nosniff',
    '  Referrer-Policy: strict-origin-when-cross-origin',
    ...(shop.demo ? ['  X-Robots-Tag: noindex, nofollow'] : []),
    ...['woff2', 'jpg'].flatMap((ext) => [`/*.${ext}`, '  Cache-Control: public, max-age=31536000, immutable']),
    '',
  ].join('\n');

  // Everything is ready, so the old folder can be replaced now.
  const out = path.join(root, 'dist', slug);
  fs.rmSync(out, { recursive: true, force: true });
  fs.mkdirSync(out, { recursive: true });
  for (const [name, data] of Object.entries(files)) fs.writeFileSync(path.join(out, name), data);
  return { shop, out, files };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const { shop, out } = await build(process.argv[2]);
    const ago = shop.stockAge === 0 ? 'today' : `${shop.stockAge} day(s) ago`;
    console.log(`\nDone: ${shop.name[0]}`);
    console.log(`  Website folder   ${path.relative(process.cwd(), out)}`);
    console.log(`  Counter poster   ${path.relative(process.cwd(), path.join(out, 'poster.html'))}  (QR opens ${shop.website})`);
    console.log(`  Medicines        ${shop.stock.length}, stock date ${shop.stockUpdated} (${ago})`);
    console.log(`  Demo mode        ${shop.demo ? 'ON (demo bar shown, hidden from Google)' : 'OFF (real site)'}`);
    if (shop.stockAge > 7) console.log('\nCHECK: The stock date is more than 7 days old. Update stock.csv, then change "stockUpdated" in shop.json.');
    if (/\.example$/.test(new URL(shop.website).hostname)) console.log('\nNOTE: "website" in shop.json is a sample address, so the QR code will not open yet. See "set the real address" in README.md.');
    console.log('');
  } catch (e) {
    if (!(e instanceof ShopError)) throw e;
    console.error(`\nBUILD STOPPED: ${e.message}\n`);
    e.problems.forEach((p) => console.error(`  - ${p}`));
    console.error('\nNothing was changed in dist. Fix the points above and run the command again.\n');
    process.exitCode = 1;
  }
}
