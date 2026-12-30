// Run with: npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import sharp from 'sharp';
import { build } from '../build.js';
import { loadShop, parseCsv } from '../lib/shop.js';
import { clock, parseDay, readTimings } from '../lib/hours.js';

const HOME = path.resolve(import.meta.dirname, '..');
const SAMPLE = path.join(HOME, 'shops', 'harsh');

// Makes a temporary copy of the project's shops folder with one shop in it.
function tempShop(slug = 'test-shop', change = () => {}, stock) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'medical-store-'));
  const dir = path.join(root, 'shops', slug);
  fs.mkdirSync(dir, { recursive: true });
  const json = JSON.parse(fs.readFileSync(path.join(SAMPLE, 'shop.json'), 'utf8'));
  change(json);
  fs.writeFileSync(path.join(dir, 'shop.json'), JSON.stringify(json, null, 2));
  fs.writeFileSync(path.join(dir, 'stock.csv'), stock ?? fs.readFileSync(path.join(SAMPLE, 'stock.csv')));
  return { root, slug, dir };
}
const makeReal = (j) => Object.assign(j, {
  demo: false, website: 'https://gupta-medical.pages.dev', name: 'Gupta Medical Store', nameHindi: 'गुप्ता मेडिकल स्टोर', boardColour: 'maroon',
  phone: '98765 43210', whatsapp: '', licences: [{ type: 'Form 20', number: 'UP-20-1' }], licenceHolder: 'A Gupta', licenceHolderHindi: '',
  address: 'Hazratganj, Lucknow 226001', addressHindi: '', landmark: '', landmarkHindi: '', mapLink: '',
  pharmacist: { name: 'B Verma', registrationNumber: '12345' },
});
const problemsOf = (shop) => {
  try { loadShop(shop.root, shop.slug); } catch (e) { return e.problems.join('\n'); }
  return '';
};

test('sample shop: 40 medicines, demo bar, noindex, no price columns, no government claim', async () => {
  const s = tempShop('harsh');
  const { files, shop } = await build('harsh', s.root);
  const html = files['index.html'];
  assert.equal(shop.stock.length, 40);
  assert.match(html, /Sample website, demo details/);
  assert.match(html, /<meta name="robots" content="noindex/);
  assert.match(files._headers, /X-Robots-Tag: noindex/);
  assert.doesNotMatch(html.split('<body>')[1], /PTR|PTC/);
  assert.doesNotMatch(html + files['poster.html'], /fsda|approved|government/i);
});

test('real shop: no demo bar, no noindex, small photo without location data', async () => {
  const s = tempShop('gupta', makeReal, 'brand,generic,manufacturer,availability\nDolo 650,Paracetamol,Micro Labs,In stock\n');
  await sharp({ create: { width: 3000, height: 4000, channels: 3, background: '#888' } })
    .withExif({ IFD3: { GPSLatitude: '26/1 50/1 0/1' } }).jpeg().toFile(path.join(s.dir, 'pharmacist.JPG'));
  const { files, shop } = await build('gupta', s.root);
  assert.doesNotMatch(files['index.html'] + files['poster.html'], /class="demo"|class="sample"|Harsh|हर्ष/);
  assert.doesNotMatch(files['index.html'], /noindex/);
  assert.doesNotMatch(files._headers, /noindex/);
  assert.match(files['index.html'], /#8c1a2e/);
  assert.match(files['index.html'], /wa\.me\/919876543210/); // WhatsApp empty: the phone number is used
  assert.match(shop.mapLink, /query=Gupta%20Medical%20Store%2C%20Hazratganj/);
  const photo = Object.entries(files).find(([f]) => f.startsWith('pharmacist-'))[1];
  const meta = await sharp(photo).metadata();
  assert.deepEqual([meta.width, meta.height, meta.exif], [480, 600, undefined]);
});

test('hospital pharmacy: PTR and PTC are shown and must be filled', async () => {
  const good = tempShop('h', (j) => { j.hospitalPharmacy = true; },
    'brand,generic,manufacturer,ptr,ptc,availability\nDolo 650,Paracetamol,Micro Labs,₹24.5,"1,030.00",In stock\n');
  const { files } = await build('h', good.root);
  assert.match(files['index.html'], /₹24\.50/);
  assert.match(files['index.html'], /₹1030\.00/);
  const bad = tempShop('h', (j) => { j.hospitalPharmacy = true; },
    'brand,generic,manufacturer,ptr,ptc,availability\nDolo 650,Paracetamol,Micro Labs,24.5,,In stock\n');
  assert.match(problemsOf(bad), /line 2: "ptc" must be a price/);
  assert.match(problemsOf(tempShop('h', (j) => { j.hospitalPharmacy = true; })), /Missing: ptr, ptc/);
});

for (const [label, change, expected] of [
  ['licence number', (j) => { j.licences[1].number = ' '; }, /Drug licence number 2 .* is empty/],
  ['all licences', (j) => { j.licences = []; }, /Drug licence number .* is empty/],
  ['licence holder', (j) => { j.licenceHolder = ''; }, /Licence holder name .* is empty/],
  ['pharmacist name', (j) => { j.pharmacist.name = ''; }, /Pharmacist name .* is empty/],
  ['pharmacist registration', (j) => { delete j.pharmacist.registrationNumber; }, /Pharmacist registration number .* is empty/],
  ['whole pharmacist part', (j) => { delete j.pharmacist; }, /Pharmacist name .* is empty/],
  ['address', (j) => { j.address = ''; }, /Shop address .* is empty/],
  ['demo written as text', (j) => { j.demo = 'false'; }, /"demo" must be true or false/],
  ['future stock date', (j) => { j.stockUpdated = '2999-01-01'; }, /in the future/],
  ['date that does not exist', (j) => { j.stockUpdated = '2026-02-30'; }, /must be a date/],
  ['short phone number', (j) => { j.phone = '12345'; }, /"phone" must be a 10 digit number/],
  ['wrong timing', (j) => { j.timings.monday = '8 to 10'; }, /"monday" must look like/],
]) {
  test(`stops when this is wrong or empty: ${label}`, () => assert.match(problemsOf(tempShop('t', change)), expected));
}

test('a real shop cannot go out with sample details', () => {
  const text = problemsOf(tempShop('t', (j) => { j.demo = false; }));
  for (const word of ['DEMO-20-0000', 'Demo Pharmacist', '00000 00000', 'harsh-pharmacy.example', 'photo is missing']) {
    assert.ok(text.includes(word), word);
  }
});

test('a failed build keeps the old site', async () => {
  const s = tempShop('t');
  const { out } = await build('t', s.root);
  fs.writeFileSync(path.join(s.dir, 'shop.json'), '{ "demo": true,, }');
  await assert.rejects(build('t', s.root), (e) => /shop\.json has a typing mistake near line 1/.test(e.problems[0]));
  assert.ok(fs.existsSync(path.join(out, 'index.html')));
});

test('command: clear message and error code 1', () => {
  const run = spawnSync('node', [path.join(HOME, 'build.js'), 'nobody'], { encoding: 'utf8' });
  assert.equal(run.status, 1);
  assert.match(run.stderr, /BUILD STOPPED[\s\S]*no folder shops\/nobody[\s\S]*harsh/);
  assert.equal(spawnSync('node', [path.join(HOME, 'build.js')], { encoding: 'utf8' }).status, 1);
  assert.equal(spawnSync('node', [path.join(HOME, 'build.js'), '../lib'], { encoding: 'utf8' }).status, 1);
});

test('stock.csv: Excel files, commas in names, and unsafe text', async () => {
  assert.deepEqual(parseCsv('\uFEFFa,b\r\n"x, y","say ""hi"""\r\n').slice(0, 2), [['a', 'b'], ['x, y', 'say "hi"']]);
  const s = tempShop('t', () => {}, '\uFEFFBrand,Generic,Manufacturer,Availability\r\n<b>X</b>,"A, B",C & D,OUT OF STOCK\r\n,,,\r\n');
  const { files, shop } = await build('t', s.root);
  assert.equal(shop.stock.length, 1);
  assert.doesNotMatch(files['index.html'], /<b>X/);
  assert.match(problemsOf(tempShop('t', () => {}, 'brand,generic,manufacturer,availability\nA,B,C,maybe\n,B,C,yes\n')),
    /line 2: availability "maybe"[\s\S]*line 3: "brand" is empty/);
});

test('timings', () => {
  assert.deepEqual(parseDay('08:00-14:00, 16:00-21:00'), [[480, 840], [960, 1260]]);
  assert.deepEqual(parseDay('18:00-01:00'), [[1080, 1500]]);
  assert.equal(parseDay(''), null);
  assert.equal(parseDay('25:00-26:00'), null);
  assert.deepEqual(clock(510), ['8:30 am', 'सुबह 8:30 बजे']);
  assert.deepEqual(clock(1500), ['1 am', 'रात 1 बजे']);
  const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
  assert.deepEqual(readTimings(Object.fromEntries(days.map((d) => [d, '24 hours']))).lines.map((l) => l.days[0]), ['Every day']);
});
