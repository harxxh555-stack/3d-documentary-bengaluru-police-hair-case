// SHOP comes from build.js: { titles, week, days }
(() => {
  const html = document.documentElement;
  const $ = (id) => document.getElementById(id);
  const L = () => (html.lang === 'hi' ? 1 : 0);

  /* ---------- Open or closed sign (always Indian time) ---------- */
  function showStatus() {
    const now = new Date(Date.now() + 330 * 60000);
    const day = now.getUTCDay();
    const min = now.getUTCHours() * 60 + now.getUTCMinutes();
    const sign = $('sign');
    const slot = SHOP.week[day].find((s) => min >= s[0] && min < s[1])
      || SHOP.week[(day + 6) % 7].find((s) => min + 1440 < s[1]); // opened yesterday, closes after midnight
    let text;
    if (slot) {
      const allDay = slot[1] - slot[0] === 1440;
      text = L()
        ? ['दुकान खुली है', allDay ? '24 घंटे' : `${slot[3][1]} तक`]
        : ['Open now', allDay ? '24 hours' : `closes ${slot[3][0]}`];
    } else {
      let next = '';
      for (let i = 0; i < 8 && !next; i++) {
        const s = SHOP.week[(day + i) % 7].find((x) => i > 0 || x[0] > min);
        if (!s) continue;
        const when = i === 0 ? ['', ''] : i === 1 ? ['tomorrow ', 'कल '] : SHOP.days[(day + i) % 7].map((d) => d + ' ');
        next = L() ? `${when[1]}${s[2][1]} खुलेगी` : `opens ${when[0]}${s[2][0]}`;
      }
      text = [L() ? 'दुकान बंद है' : 'Closed now', next];
    }
    sign.textContent = '';
    const b = document.createElement('b');
    b.textContent = text[0];
    sign.append(b, text[1] ? `, ${text[1]}` : '');
    sign.hidden = false;
    $('front').classList.toggle('closed', !slot);
    document.querySelectorAll('.timings li').forEach((li) => li.classList.toggle('today', li.dataset.days.includes(day)));
  }

  /* ---------- Medicine search ---------- */
  const FIRST = 12; // rows shown before "Show all"
  const rows = [...$('stock').tBodies[0].rows];
  const digits = (s) => s.replace(/[०-९]/g, (d) => d.charCodeAt(0) - 2406);
  const squash = (s) => digits(s.toLowerCase()).replace(/[^a-z0-9]/g, '');

  // "Sound" of a word: only its consonants. डोलो, Dolo and Dollo all become "dl".
  // This lets people type in Hindi, or make a small spelling mistake.
  const HINDI = {
    क: 'k', ख: 'k', ग: 'g', घ: 'g', ङ: 'n', च: 'k', छ: 'k', ज: 'j', झ: 'j', ञ: 'n', ट: 't', ठ: 't', ड: 'd', ढ: 'd', ण: 'n',
    त: 't', थ: 't', द: 'd', ध: 'd', न: 'n', प: 'p', फ: 'f', ब: 'b', भ: 'b', म: 'm', र: 'r', ल: 'l', व: 'v', श: 's', ष: 's', स: 's', 'ं': 'n',
  };
  const sound = (word) => digits(word.toLowerCase().normalize('NFD'))
    .replace(/[\u0900-\u097f]/g, (c) => HINDI[c] || '')
    .replace(/ph/g, 'f').replace(/sh/g, 's').replace(/x/g, 'ks').replace(/q/g, 'k').replace(/z/g, 'j').replace(/w/g, 'v')
    .replace(/ch/g, 'k').replace(/c(?=[eiy])/g, 's').replace(/c/g, 'k').replace(/g(?=[eiy])/g, 'j')
    .replace(/[^a-z0-9]|[aeiouyh]/g, '').replace(/([a-z])\1+/g, '$1');
  const words = (s) => s.split(/[\s+()/,-]+/).filter(Boolean);

  const list = rows.map((row) => {
    const text = [...row.cells].slice(0, 3).map((c) => c.textContent).join(' ');
    return { row, plain: squash(text), sounds: words(text).map(sound).filter(Boolean) };
  });

  function find(query) {
    const parts = words(query.trim());
    const hindi = /[\u0900-\u097f]/.test(query);
    if (!hindi) {
      const keys = parts.map(squash).filter(Boolean);
      const exact = keys.length ? list.filter((m) => keys.every((k) => m.plain.includes(k))) : [];
      if (exact.length || !keys.length) return { found: exact, similar: false };
    }
    const keys = parts.map(sound).filter(Boolean);
    const long = hindi || keys.join('').length > 2; // one or two English letters are too few to guess from
    const found = keys.length && long ? list.filter((m) => keys.every((k) => m.sounds.some((s) => s.startsWith(k)))) : [];
    return { found, similar: found.length > 0 };
  }

  let showAll = rows.length <= FIRST + 3;
  function showStock() {
    const query = $('q').value;
    const searching = query.trim() !== '';
    const { found, similar } = searching ? find(query) : { found: list, similar: false };
    const visible = new Set((searching || showAll ? found : found.slice(0, FIRST)).map((m) => m.row));
    rows.forEach((row) => { row.hidden = !visible.has(row); });

    const n = found.length;
    const count = $('count');
    count.textContent = searching && !n ? '' : L()
      ? (searching ? `${n} ${n === 1 ? 'दवा मिली' : 'दवाएँ मिलीं'}` : `सूची में ${n} दवाएँ`)
      : (searching ? `${n} ${n === 1 ? 'medicine' : 'medicines'} found` : `${n} medicines in the list`);
    if (similar) {
      const like = document.createElement('span');
      like.className = 'like';
      like.textContent = L()
        ? 'ये नाम सुनने में मिलते-जुलते हैं। पर्चे से सही नाम मिला लें।'
        : 'These names sound similar. Match the exact name with your prescription.';
      count.append(like);
    }
    $('stock').hidden = searching && !n;
    $('none').hidden = !(searching && !n);
    $('clear').hidden = !query;
    $('more').hidden = searching || showAll;
    $('more').textContent = L() ? `सभी ${rows.length} दवाएँ देखें` : `Show all ${rows.length} medicines`;
  }
  $('q').addEventListener('input', showStock);
  $('search').addEventListener('submit', (e) => { e.preventDefault(); $('q').blur(); });
  $('clear').addEventListener('click', () => { $('q').value = ''; showStock(); $('q').focus(); });
  $('more').addEventListener('click', () => {
    showAll = true;
    showStock();
    const next = rows[FIRST];
    if (next) { next.tabIndex = -1; next.focus({ preventScroll: true }); }
  });

  /* ---------- Language ---------- */
  const buttons = document.querySelectorAll('.lang button');
  function showLanguage() {
    document.title = SHOP.titles[L()];
    buttons.forEach((b) => b.setAttribute('aria-pressed', b.dataset.lang === html.lang));
    showStatus();
    showStock();
  }
  buttons.forEach((b) => b.addEventListener('click', () => {
    html.lang = b.dataset.lang;
    try { localStorage.setItem('lang', html.lang); } catch { /* private mode: works for this visit only */ }
    showLanguage();
  }));

  showLanguage();
  setInterval(showStatus, 60000);
})();
