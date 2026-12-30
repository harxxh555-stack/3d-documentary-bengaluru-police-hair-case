// Small drawings made in code, so the page needs no image downloads.

const icon = (body) => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${body}</svg>`;

export const ICONS = {
  call: icon('<path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.55 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1 11.4 11.4 0 0 0 .55 3.6 1 1 0 0 1-.25 1z"/>'),
  chat: icon('<path fill-rule="evenodd" d="M12 2a10 10 0 0 0-8.6 15L2 22l5.1-1.3A10 10 0 1 0 12 2zM8.3 6.7c.3 0 .6 0 .8.5l.8 1.9c.1.3 0 .6-.2.8l-.7.8c.8 1.5 2 2.6 3.5 3.3l.9-1.1c.2-.3.5-.3.8-.2l1.9.9c.4.2.5.4.5.7 0 1.6-1.2 2.7-2.7 2.7-3.8 0-7.4-3.8-7.4-7.3 0-1.7 1-3 1.8-3z"/>'),
  pin: icon('<path fill-rule="evenodd" d="M12 2a7.5 7.5 0 0 0-7.5 7.5C4.5 15 12 22 12 22s7.5-7 7.5-12.5A7.5 7.5 0 0 0 12 2zm0 10.3a2.8 2.8 0 1 1 0-5.6 2.8 2.8 0 0 1 0 5.6z"/>'),
  search: icon('<path d="M10 3a7 7 0 1 0 4.2 12.6l5.1 5.1 1.4-1.4-5.1-5.1A7 7 0 0 0 10 3zm0 2.2a4.8 4.8 0 1 1 0 9.6 4.8 4.8 0 0 1 0-9.6z"/>'),
  in: icon('<path fill-rule="evenodd" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm-1.4 14.6-4.2-4.2 1.7-1.7 2.5 2.5 5.3-5.3 1.7 1.7z"/>'),
  low: icon('<path fill-rule="evenodd" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 2.4a7.6 7.6 0 0 1 0 15.2z"/>'),
  out: icon('<path fill-rule="evenodd" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm4.5 12.8-1.7 1.7L12 13.7l-2.8 2.8-1.7-1.7 2.8-2.8-2.8-2.8 1.7-1.7 2.8 2.8 2.8-2.8 1.7 1.7-2.8 2.8z"/>'),
};

// A plain empty photo frame. It is not a drawing of a person on purpose.
export const PHOTO_PLACEHOLDER = '<svg viewBox="0 0 120 90" aria-hidden="true"><rect x="3" y="3" width="114" height="84" rx="6" fill="none" stroke="currentColor" stroke-width="5"/><path d="M12 76l28-34 20 23 15-17 33 28z" fill="currentColor"/><circle cx="84" cy="27" r="9" fill="currentColor"/></svg>';

// The medicine shelf. The shop folder name decides the arrangement, so every shop gets its own shelf.
export function shelf(slug) {
  let seed = [...slug].reduce((s, c) => Math.imul(s ^ c.charCodeAt(0), 16777619) >>> 0, 2166136261);
  const rnd = () => {
    seed = (seed + 0x6d2b79f5) >>> 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const between = (a, b) => Math.round(a + rnd() * (b - a));
  const pick = (list) => list[Math.floor(rnd() * list.length)];
  const inks = ['#1f7a53', '#c8372d', '#1d5fa6', '#e08a12', '#6d3a86', '#0f7f86'];
  const rect = (x, y, w, h, fill, r) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"${r ? ` rx="${r}"` : ''}/>`;

  const draw = {
    // White carton with a coloured band
    carton(x, base) {
      const w = between(26, 44), h = between(44, 66), ink = pick(inks), y = base - h;
      return [w, rect(x, y, w, h, '#fff', 2) + rect(x, y + 8, w, between(10, 18), ink)
        + rect(x + 5, base - 14, w - 12, 3, '#9aa59d') + rect(x + 5, base - 8, w - 20, 3, '#c5cdc7')];
    },
    // Coloured carton with a white label
    colourCarton(x, base) {
      const w = between(28, 46), h = between(40, 62), y = base - h;
      return [w, rect(x, y, w, h, pick(inks), 2) + rect(x + 5, y + 9, w - 10, 14, '#fff', 1) + rect(x + 5, base - 10, w - 14, 3, '#ffffffb0')];
    },
    // Amber syrup bottle
    syrup(x, base) {
      const h = between(42, 52), y = base - h;
      return [26, rect(x + 7, y - 11, 12, 12, '#f7f5ee', 2) + rect(x, y, 26, h, '#8a4413', 6) + rect(x, y + 14, 26, h - 24, '#fff') + rect(x, y + 18, 26, 7, pick(inks))];
    },
    // A few flat packs, one on top of the other
    pile(x, base) {
      const n = between(3, 5);
      let out = '';
      for (let k = 1; k <= n; k++) {
        const s = between(0, 5);
        out += rect(x + s, base - k * 12, 50, 11, k % 2 ? '#fff' : pick(inks), 1) + rect(x + s + 6, base - k * 12 + 4, 18, 3, k % 2 ? pick(inks) : '#fff');
      }
      return [56, out];
    },
    // Wide plastic jar
    jar(x, base) {
      const h = between(36, 44), y = base - h;
      return [38, rect(x + 3, y - 8, 32, 9, pick(inks), 2) + rect(x, y, 38, h, '#fff', 5) + rect(x, y + 12, 38, 14, pick(inks))];
    },
  };

  const WIDTH = 960;
  let items = '';
  for (const base of [82, 168]) {
    let x = 4;
    while (x < WIDTH - 60) {
      // The same product usually stands in a small group on a real shelf.
      const kind = draw[pick(['carton', 'carton', 'colourCarton', 'syrup', 'pile', 'jar'])];
      const saved = seed;
      for (let n = between(1, 3); n > 0 && x < WIDTH - 60; n--) {
        seed = saved;
        const [w, svg] = kind(x, base);
        items += svg;
        x += w + 3;
      }
      seed = (saved + 7919) >>> 0;
      x += between(2, 12);
    }
    items += rect(0, base, WIDTH, 8, '#a87443') + rect(0, base + 8, WIDTH, 3, '#7c5230');
  }
  return `<svg class="shelf" viewBox="0 0 1920 179" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><defs><g id="s">${items}</g></defs><use href="#s"/><use href="#s" x="960"/></svg>`;
}
