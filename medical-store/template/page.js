// The website page. Every text is written twice, [English, Hindi]. CSS shows only the chosen one.

import { ICONS, PHOTO_PLACEHOLDER, shelf } from '../lib/art.js';

export const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

// Text in both languages. When both are the same, it is written once.
export const t = ([en, hi]) => (en === hi ? esc(en) : `<span lang="en">${esc(en)}</span><span lang="hi">${esc(hi)}</span>`);

const MONTHS = [
  ['January', 'जनवरी'], ['February', 'फ़रवरी'], ['March', 'मार्च'], ['April', 'अप्रैल'], ['May', 'मई'], ['June', 'जून'],
  ['July', 'जुलाई'], ['August', 'अगस्त'], ['September', 'सितंबर'], ['October', 'अक्टूबर'], ['November', 'नवंबर'], ['December', 'दिसंबर'],
];
export function longDate(iso) {
  const [y, m, d] = iso.split('-').map(Number);
  return [0, 1].map((l) => `${d} ${MONTHS[m - 1][l]} ${y}`);
}

export const websiteText = (url) => url.replace(/^https:\/\//, '').replace(/\/$/, '');

const STATUS = { in: ['In stock', 'उपलब्ध है'], low: ['Low stock', 'कम स्टॉक'], out: ['Out of stock', 'उपलब्ध नहीं'] };

// Headings use the shop board letters. build.js reads these to make small font files.
export const HEADINGS = {
  licence: ['Licence details', 'लाइसेंस की जानकारी'],
  pharmacist: ['Our pharmacist', 'हमारे फार्मासिस्ट'],
  stock: ['Medicine stock', 'दवाओं का स्टॉक'],
  timings: ['Shop timings', 'दुकान का समय'],
  address: ['Shop address', 'दुकान का पता'],
};

export function page(shop, { css, js, photo, fonts }) {
  const { name, hospital } = shop;
  const call = `tel:+91${shop.phone}`;
  const chat = `https://wa.me/91${shop.whatsapp}?text=${encodeURIComponent(`Hello ${name[0]}, I saw your website.`)}`;
  const columns = [
    ['Brand name', 'ब्रांड नाम'], ['Generic name', 'जेनेरिक नाम'], ['Manufacturer', 'निर्माता कंपनी'],
    ...(hospital ? [['PTR (purchase price)', 'PTR (खरीद मूल्य)'], ['PTC (price to patient)', 'PTC (मरीज़ के लिए मूल्य)']] : []),
    ['Availability', 'उपलब्धता'],
  ];
  const titles = [
    `${name[0]} | Licence, pharmacist and medicine stock`,
    `${name[1]} | लाइसेंस, फार्मासिस्ट और दवाओं का स्टॉक`,
  ];
  const linkOut = 'target="_blank" rel="noopener"';

  const rows = shop.stock.map((m) => `<tr role="row"><th role="rowheader" scope="row">${esc(m.brand)}</th><td role="cell" class="g">${esc(m.generic)}</td><td role="cell" class="m">${esc(m.manufacturer)}</td>${
    hospital ? `<td role="cell" class="p ptr">₹${m.ptr}</td><td role="cell" class="p ptc">₹${m.ptc}</td>` : ''
  }<td role="cell" class="a"><span class="tag ${m.status}">${ICONS[m.status]}${t(STATUS[m.status])}</span></td></tr>`).join('\n');

  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(titles[0])}</title>
<meta name="description" content="${esc(`${name[0]}, ${shop.address[0]}. Drug licence details, pharmacist details, medicine stock and shop timings.`)}">
${shop.demo ? '<meta name="robots" content="noindex, nofollow">\n' : `<link rel="canonical" href="${esc(shop.website)}">\n`}<meta name="theme-color" content="${shop.colour.board}">
<meta name="format-detection" content="telephone=no">
<meta property="og:title" content="${esc(name[0])}">
<meta property="og:description" content="${esc('See our licence, pharmacist and medicine stock.')}">
<link rel="icon" href="data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="${shop.colour.board}"/><path d="M13 6h6v7h7v6h-7v7h-6v-7H6v-6h7z" fill="#ffd43b"/></svg>`)}">
<link rel="preload" href="${fonts.board}" as="font" type="font/woff2" crossorigin>
<style>
${css}
</style>
<script>
(function(d){var l;try{l=localStorage.getItem('lang')}catch(e){}
if(l!=='en'&&l!=='hi')l=/^hi/i.test(navigator.language||'')?'hi':'en';d.lang=l;d.className='js'})(document.documentElement)
</script>
</head>
<body>
<header>
${shop.demo ? `<p class="demo">${t(['Sample website, demo details', 'नमूना वेबसाइट, डेमो जानकारी'])}</p>` : ''}
<div class="lang" role="group" aria-label="Language / भाषा">
<span aria-hidden="true">Language / भाषा</span>
<button type="button" data-lang="en" lang="en">English</button><button type="button" data-lang="hi" lang="hi">हिन्दी</button>
</div>

<div class="board">
<svg class="cross" viewBox="0 0 32 32" aria-hidden="true"><path d="M11 2h10v9h9v10h-9v9H11v-9H2V11h9z"/></svg>
<div>
<h1${Math.max(...name.map((n) => n.length)) > 22 ? ' class="long"' : ''}>${t(name)}</h1>
${name[0] === name[1] ? '' : `<p class="other" aria-hidden="true">${t([name[1], name[0]])}</p>`}
${shop.tagline[0] ? `<p class="tagline">${t(shop.tagline)}</p>` : ''}
</div>
</div>
<div class="front" id="front">
${shelf(shop.slug)}
<div class="shutter"></div>
<p class="sign" id="sign" hidden></p>
</div>
<nav class="counter" aria-label="Contact">
<a class="btn main" href="${call}">${ICONS.call}<span>${t(['Call', 'कॉल करें'])} <b>${esc(shop.phoneText)}</b></span></a>
<a class="btn" href="${esc(chat)}" ${linkOut}>${ICONS.chat}<span>${t(['WhatsApp', 'व्हाट्सऐप'])}</span></a>
<a class="btn" href="${esc(shop.mapLink)}" ${linkOut}>${ICONS.pin}<span>${t(['Directions', 'रास्ता देखें'])}</span></a>
</nav>
</header>

<main>
<div class="wall">
<div class="wrap two">
<section class="licence" aria-labelledby="h-licence">
<h2 id="h-licence">${t(HEADINGS.licence)}</h2>
<div class="frame">
<dl>
${shop.licences.map((l) => `<div><dt>${t(['Drug licence number', 'ड्रग लाइसेंस नंबर'])}${l.type ? ` <span class="type">${esc(l.type)}</span>` : ''}</dt><dd class="number">${esc(l.number)}</dd></div>`).join('\n')}
<div class="wide"><dt>${t(['Licence holder', 'लाइसेंस धारक'])}</dt><dd>${t(shop.holder)}</dd></div>
<div class="wide"><dt>${t(['Full shop address', 'दुकान का पूरा पता'])}</dt><dd>${t(name)}, ${t(shop.address)}</dd></div>
</dl>
</div>
</section>

<section class="pharmacist" aria-labelledby="h-pharmacist">
<h2 id="h-pharmacist">${t(HEADINGS.pharmacist)}</h2>
<div class="card">
${photo
    ? `<img src="${photo.file}" width="${photo.width}" height="${photo.height}" alt="${esc(shop.pharmacist.name[0])}" loading="lazy">`
    : `<div class="nophoto">${PHOTO_PLACEHOLDER}<span>${t(['Pharmacist photo', 'फार्मासिस्ट की फोटो'])}</span></div>`}
<dl>
<div><dt>${t(['Name', 'नाम'])}</dt><dd>${t(shop.pharmacist.name)}</dd></div>
<div><dt>${t(['Registration number', 'रजिस्ट्रेशन नंबर'])}</dt><dd class="number">${esc(shop.pharmacist.registration)}</dd></div>
</dl>
</div>
</section>
</div>
</div>

<section class="stock" aria-labelledby="h-stock">
<div class="wrap">
<div class="top">
<h2 id="h-stock">${t(HEADINGS.stock)}</h2>
<p class="stamp"><span>${t(['Last updated', 'आख़िरी अपडेट'])}</span> <time datetime="${shop.stockUpdated}">${t(longDate(shop.stockUpdated))}</time></p>
</div>
<form class="search" id="search" role="search">
<label for="q">${t(['Search medicine', 'दवा खोजें'])}</label>
<p id="q-help">${t(['Type the brand, generic or company name', 'ब्रांड, जेनेरिक या कंपनी का नाम लिखें'])}</p>
<div class="box">${ICONS.search}<input id="q" type="text" inputmode="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" spellcheck="false" aria-describedby="q-help"><button type="button" id="clear" hidden>${t(['Clear', 'मिटाएँ'])}</button></div>
</form>
<p class="count" id="count" role="status"></p>
<table role="table" id="stock">
<thead role="rowgroup"><tr role="row">${columns.map((c) => `<th role="columnheader" scope="col">${t(c)}</th>`).join('')}</tr></thead>
<tbody role="rowgroup">
${rows}
</tbody>
</table>
<button type="button" class="more" id="more" hidden></button>
<div class="none" id="none" hidden>
<p><strong>${t(['No medicine found with this name.', 'इस नाम की कोई दवा नहीं मिली।'])}</strong> ${t(['Check the spelling, or call the shop and ask.', 'नाम दोबारा देखें, या दुकान पर फ़ोन करके पूछें।'])}</p>
<a class="btn main" href="${call}">${ICONS.call}<span>${t(['Call', 'कॉल करें'])} <b>${esc(shop.phoneText)}</b></span></a>
</div>
<p class="note">${t(['Stock changes during the day. Please call before you come.', 'स्टॉक दिन में बदल सकता है। आने से पहले फ़ोन कर लें।'])}</p>
</div>
</section>

<section class="visit">
<div class="wrap two">
<div>
<h2>${t(HEADINGS.timings)}</h2>
<ul class="timings">
${shop.timings.lines.map((l) => `<li data-days="${l.dayNumbers.join('')}"><span>${t(l.days)}</span><b>${l.hours.map(t).join('<br>')}</b></li>`).join('\n')}
</ul>
</div>
<div>
<h2>${t(HEADINGS.address)}</h2>
<address>${t(name)}<br>${t(shop.address)}${shop.landmark[0] ? `<br>${t(shop.landmark)}` : ''}</address>
<a class="btn main" href="${esc(shop.mapLink)}" ${linkOut}>${ICONS.pin}<span>${t(['Open in Google Maps', 'गूगल मैप पर देखें'])}</span></a>
</div>
</div>
</section>
</main>

<footer>
<div class="wrap">
<p class="fname">${t(name)}</p>
<p>${t(['Drug licence', 'ड्रग लाइसेंस'])}: ${shop.licences.map((l) => `<span class="nb">${esc(l.number)}</span>`).join(', ')}</p>
<p>${t(['Phone', 'फ़ोन'])}: <a href="${call}">${esc(shop.phoneText)}</a></p>
<p class="small">${t([
    'This website only gives information. No orders or payments are taken here. For advice about any medicine, ask your doctor.',
    'यह वेबसाइट केवल जानकारी के लिए है। यहाँ ऑर्डर या भुगतान नहीं लिया जाता। दवा के बारे में सलाह अपने डॉक्टर से लें।',
  ])}</p>
</div>
</footer>
<script>
const SHOP = ${JSON.stringify({ titles, week: shop.timings.week, days: shop.timings.dayNames }).replace(/</g, '\\u003c')};
${js}
</script>
</body>
</html>
`;
}
