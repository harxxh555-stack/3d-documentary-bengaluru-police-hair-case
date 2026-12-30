// Turns the "timings" in shop.json into text (English and Hindi) and into minutes for the "Open now" sign.

const DAYS = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
const DAY_NAMES = {
  sunday: ['Sunday', 'रविवार'],
  monday: ['Monday', 'सोमवार'],
  tuesday: ['Tuesday', 'मंगलवार'],
  wednesday: ['Wednesday', 'बुधवार'],
  thursday: ['Thursday', 'गुरुवार'],
  friday: ['Friday', 'शुक्रवार'],
  saturday: ['Saturday', 'शनिवार'],
};
const WEEK = [...DAYS.slice(1), 'sunday']; // Monday first, for the list on the page

export function clock(minutes) {
  const h = Math.floor(minutes / 60) % 24;
  const m = minutes % 60;
  const time = `${h % 12 || 12}${m ? ':' + String(m).padStart(2, '0') : ''}`;
  if (m === 0 && h === 0) return ['12 midnight', 'रात 12 बजे'];
  if (m === 0 && h === 12) return ['12 noon', 'दोपहर 12 बजे'];
  const part = h >= 4 && h < 12 ? 'सुबह' : h >= 12 && h < 16 ? 'दोपहर' : h >= 16 && h < 20 ? 'शाम' : 'रात';
  return [`${time} ${h < 12 ? 'am' : 'pm'}`, `${part} ${time} बजे`];
}

// "08:00-14:00, 16:00-21:00" -> [[480, 840], [960, 1260]]. Returns null when the text is not valid.
export function parseDay(text) {
  const value = String(text ?? '').trim().toLowerCase();
  if (value === 'closed') return [];
  if (value === '24 hours') return [[0, 1440]];
  const slots = [];
  for (const part of value.split(',')) {
    const m = part.trim().match(/^(\d{1,2}):(\d{2})\s*(?:-|–|to)\s*(\d{1,2}):(\d{2})$/);
    if (!m) return null;
    const [h1, m1, h2, m2] = m.slice(1).map(Number);
    if (h1 > 23 || h2 > 24 || m1 > 59 || m2 > 59 || (h2 === 24 && m2)) return null;
    const open = h1 * 60 + m1;
    let close = h2 * 60 + m2;
    if (close <= open) close += 1440; // closes after midnight
    slots.push([open, close]);
  }
  return slots;
}

export function readTimings(timings, problem) {
  const byDay = {};
  for (const day of WEEK) {
    const slots = parseDay(timings?.[day]);
    if (!slots) {
      problem(`"timings" > "${day}" must look like "08:00-22:00", "08:00-14:00, 16:00-21:00", "24 hours" or "closed".`);
    }
    byDay[day] = slots ?? [];
  }

  // Days next to each other with the same timing become one line, such as "Monday to Saturday".
  const lines = [];
  for (const day of WEEK) {
    const key = JSON.stringify(byDay[day]);
    const last = lines.at(-1);
    if (last?.key === key) last.days.push(day);
    else lines.push({ key, days: [day], slots: byDay[day] });
  }

  return {
    lines: lines.map(({ days, slots }) => ({
      dayNumbers: days.map((d) => DAYS.indexOf(d)),
      days: [0, 1].map((l) => {
        if (days.length === 7) return ['Every day', 'हर दिन'][l];
        const first = DAY_NAMES[days[0]][l];
        const last = DAY_NAMES[days.at(-1)][l];
        if (days.length === 1) return first;
        if (days.length === 2) return [`${first} and ${last}`, `${first} और ${last}`][l];
        return [`${first} to ${last}`, `${first} से ${last}`][l];
      }),
      hours: slots.length === 0
        ? [['Closed', 'बंद']]
        : slots.map(([o, c]) => c - o === 1440
          ? ['Open 24 hours', '24 घंटे खुला']
          : [`${clock(o)[0]} to ${clock(c)[0]}`, `${clock(o)[1]} से ${clock(c)[1]}`]),
    })),
    // For site.js. Sunday is 0. Each slot is [open minute, close minute, open text, close text].
    week: DAYS.map((d) => byDay[d].map(([o, c]) => [o, c, clock(o), clock(c)])),
    dayNames: DAYS.map((d) => DAY_NAMES[d]),
  };
}
