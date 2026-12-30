// Reads one shop's folder and checks everything before any page is made.

import fs from 'node:fs';
import path from 'node:path';
import { readTimings } from './hours.js';

export const BOARD_COLOURS = {
  green: { board: '#0b5a3c', deep: '#063625', wall: '#eaf3e4' },
  blue: { board: '#0c4a94', deep: '#072d5c', wall: '#e8f0f7' },
  maroon: { board: '#8c1a2e', deep: '#560d1a', wall: '#f8ece6' },
};

const AVAILABILITY = {
  'in stock': 'in', available: 'in', yes: 'in',
  'low stock': 'low', limited: 'low', low: 'low',
  'out of stock': 'out', 'not available': 'out', out: 'out', no: 'out',
};

export class ShopError extends Error {
  constructor(shop, problems) {
    super(`${shop}: ${problems.length} problem(s)`);
    this.problems = problems;
  }
}

const clean = (v) => (typeof v === 'string' || typeof v === 'number' ? String(v).trim() : '');

export function parseCsv(text) {
  const rows = [];
  let row = [], cell = '', quoted = false;
  const input = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n') + '\n';
  for (let i = 0; i < input.length; i++) {
    const ch = input[i];
    if (quoted) {
      if (ch !== '"') cell += ch;
      else if (input[i + 1] === '"') { cell += '"'; i++; }
      else quoted = false;
    } else if (ch === '"' && cell === '') quoted = true;
    else if (ch === ',') { row.push(cell.trim()); cell = ''; }
    else if (ch === '\n') { row.push(cell.trim()); rows.push(row); row = []; cell = ''; }
    else cell += ch;
  }
  if (quoted) throw new Error('A " mark is opened but never closed.');
  return rows;
}

function readJson(file, problems) {
  const text = fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '');
  try {
    return JSON.parse(text);
  } catch (e) {
    const at = Number(e.message.match(/position (\d+)/)?.[1] ?? NaN);
    const line = Number.isNaN(at) ? '' : ` near line ${text.slice(0, at).split('\n').length}`;
    problems.push(`shop.json has a typing mistake${line}. Check for a missing comma, a missing " mark, or an extra comma at the end of a list.`);
    return null;
  }
}

function readStock(file, hospital, problems) {
  if (!fs.existsSync(file)) {
    problems.push('stock.csv is missing from the shop folder.');
    return [];
  }
  const text = fs.readFileSync(file, 'utf8');
  if (text.includes('\uFFFD')) {
    problems.push('stock.csv is not saved in the right format. In Excel choose "Save As" and then "CSV UTF-8".');
    return [];
  }
  let rows;
  try {
    rows = parseCsv(text);
  } catch (e) {
    problems.push(`stock.csv could not be read. ${e.message}`);
    return [];
  }

  const head = rows[0].map((h) => h.toLowerCase());
  const wanted = ['brand', 'generic', 'manufacturer', 'availability', ...(hospital ? ['ptr', 'ptc'] : [])];
  const missing = wanted.filter((c) => !head.includes(c));
  if (missing.length) {
    problems.push(`stock.csv: the first line must have these column names: ${wanted.join(', ')}. Missing: ${missing.join(', ')}.`);
    return [];
  }

  const stock = [];
  rows.slice(1).forEach((cells, i) => {
    if (cells.every((c) => c === '')) return;
    const where = `stock.csv line ${i + 2}`;
    if (cells.slice(head.length).some((c) => c !== '')) {
      problems.push(`${where} has too many columns. If a name has a comma in it, put " marks around the name.`);
      return;
    }
    const item = Object.fromEntries(wanted.map((c) => [c, cells[head.indexOf(c)] ?? '']));
    for (const c of ['brand', 'generic', 'manufacturer']) {
      if (!item[c]) problems.push(`${where}: "${c}" is empty.`);
    }
    item.status = AVAILABILITY[item.availability.toLowerCase()];
    if (!item.status) {
      problems.push(`${where}: availability "${item.availability}" is not known. Write "In stock", "Low stock" or "Out of stock".`);
    }
    if (hospital) {
      for (const c of ['ptr', 'ptc']) {
        const price = item[c].replace(/^(₹|rs\.?)\s*/i, '').replace(/,/g, '');
        if (!/^\d+(\.\d{1,2})?$/.test(price)) {
          problems.push(`${where}: "${c}" must be a price such as 24.50. It is "${item[c]}".`);
        }
        item[c] = Number(price).toFixed(2);
      }
    }
    stock.push(item);
  });
  if (!stock.length && !problems.length) problems.push('stock.csv has no medicines in it.');
  return stock.sort((a, b) => a.brand.localeCompare(b.brand, 'en', { numeric: true, sensitivity: 'base' }));
}

function readPhone(value, field, problem, mobileOnly) {
  let digits = clean(value).replace(/\D/g, '');
  if (digits.length === 12 && digits.startsWith('91')) digits = digits.slice(2);
  if (!mobileOnly && digits.length === 11 && digits.startsWith('0')) digits = digits.slice(1); // 0522 landline
  if (digits.length !== 10) problem(`"${field}" must be a 10 digit number, such as "98765 43210".`);
  return digits;
}

export function todayInIndia(now = Date.now()) {
  return new Date(now + 330 * 60000).toISOString().slice(0, 10);
}

export function loadShop(root, slug, today = todayInIndia()) {
  const shopsDir = path.join(root, 'shops');
  const names = fs.readdirSync(shopsDir, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name);
  if (!slug) throw new ShopError('No shop', [`Write the shop name after the command. For example: npm run build ${names[0] ?? 'harsh'}`]);
  if (!names.includes(slug)) {
    throw new ShopError(slug, [`There is no folder shops/${slug}. Shops found: ${names.join(', ') || 'none'}.`]);
  }
  if (!/^[a-z0-9-]+$/.test(slug)) {
    throw new ShopError(slug, ['The shop folder name can only have small letters, numbers and "-". For example: shops/sharma-medical']);
  }

  const dir = path.join(shopsDir, slug);
  const jsonFile = path.join(dir, 'shop.json');
  const problems = [];
  const problem = (text) => problems.push(`shop.json: ${text}`);
  if (!fs.existsSync(jsonFile)) throw new ShopError(slug, ['shop.json is missing from the shop folder.']);
  const raw = readJson(jsonFile, problems);
  if (!raw) throw new ShopError(slug, problems);

  for (const key of ['demo', 'hospitalPharmacy']) {
    if (typeof raw[key] !== 'boolean') problem(`"${key}" must be true or false, without " marks.`);
  }
  const demo = raw.demo !== false; // anything unclear stays a demo

  const need = (value, label) => {
    const text = clean(value);
    if (!text) problem(`${label} is empty. The site cannot be made without it.`);
    return text;
  };
  const pair = (obj, key) => {
    const en = clean(obj?.[key]);
    return [en, clean(obj?.[key + 'Hindi']) || en];
  };

  need(raw.name, 'Shop name ("name")');
  need(raw.licenceHolder, 'Licence holder name ("licenceHolder")');
  need(raw.address, 'Shop address ("address")');
  need(raw.pharmacist?.name, 'Pharmacist name ("pharmacist" > "name")');
  need(raw.pharmacist?.registrationNumber, 'Pharmacist registration number ("pharmacist" > "registrationNumber")');

  const licences = (Array.isArray(raw.licences) ? raw.licences : []).map((l, i) => ({
    type: clean(l?.type),
    number: need(l?.number, `Drug licence number ${i + 1} ("licences" > "number")`),
  }));
  if (!licences.length) problem('Drug licence number ("licences") is empty. The site cannot be made without it.');

  const phone = readPhone(raw.phone, 'phone', problem, false);
  const whatsapp = readPhone(raw.whatsapp || raw.phone, 'whatsapp', problem, true);

  const link = (value, field) => {
    let url;
    try { url = new URL(clean(value)); } catch { /* reported below */ }
    if (url?.protocol !== 'https:') {
      problem(`"${field}" must be a full address that starts with https://`);
      return '';
    }
    return url.href;
  };
  const website = link(raw.website, 'website');
  const address = pair(raw, 'address');
  const mapLink = clean(raw.mapLink)
    ? link(raw.mapLink, 'mapLink')
    : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${clean(raw.name)}, ${address[0]}`)}`;

  const colour = clean(raw.boardColour) || 'green';
  if (!Object.hasOwn(BOARD_COLOURS, colour)) problem(`"boardColour" must be one of: ${Object.keys(BOARD_COLOURS).join(', ')}.`);

  const timings = readTimings(raw.timings, problem);

  const stockUpdated = clean(raw.stockUpdated);
  const date = new Date(`${stockUpdated}T00:00:00Z`);
  const validDate = /^\d{4}-\d{2}-\d{2}$/.test(stockUpdated) && !Number.isNaN(+date) && date.toISOString().startsWith(stockUpdated);
  if (!validDate) problem('"stockUpdated" must be a date written as year-month-day, such as "2026-12-30".');
  else if (stockUpdated > today) problem(`"stockUpdated" is ${stockUpdated}, which is in the future. Today is ${today}.`);
  const stockAge = validDate ? Math.round((Date.parse(today) - +date) / 86400000) : 0;

  const stockFile = path.join(dir, 'stock.csv');
  const stock = readStock(stockFile, raw.hospitalPharmacy === true, problems);

  const photo = fs.readdirSync(dir).find((f) => /^pharmacist\.(jpe?g|png|webp)$/i.test(f));

  // A real shop's site must never go out with sample details left in it.
  if (!demo) {
    if (!photo) problems.push('The pharmacist photo is missing. Put it in the shop folder with the name pharmacist.jpg');
    const check = (value, where) => {
      if (value && typeof value === 'object') {
        for (const [k, v] of Object.entries(value)) check(v, where ? `${where} > ${k}` : k);
      } else if (typeof value === 'string' && /\bdemo\b|डेमो|\.example\b|^[0\s-]{6,}$/i.test(value)) {
        problem(`"${where}" still has a sample value: "${value}". Write the real one, or set "demo" to true.`);
      }
    };
    check(raw, '');
    const sample = path.join(shopsDir, 'harsh', 'stock.csv');
    if (slug !== 'harsh' && fs.existsSync(sample) && fs.existsSync(stockFile)
      && fs.readFileSync(sample, 'utf8') === fs.readFileSync(stockFile, 'utf8')) {
      problems.push('stock.csv is still the sample stock list from Harsh Pharmacy. Write the real stock of this shop.');
    }
  }

  if (problems.length) throw new ShopError(slug, problems);

  return {
    slug, dir, demo, website, mapLink, licences, phone, whatsapp, timings, stock, stockUpdated, stockAge, photo,
    hospital: raw.hospitalPharmacy,
    colour: BOARD_COLOURS[colour],
    phoneText: clean(raw.phone),
    name: pair(raw, 'name'),
    tagline: pair(raw, 'tagline'),
    holder: pair(raw, 'licenceHolder'),
    address,
    landmark: pair(raw, 'landmark'),
    pharmacist: { name: pair(raw.pharmacist, 'name'), registration: clean(raw.pharmacist.registrationNumber) },
  };
}
