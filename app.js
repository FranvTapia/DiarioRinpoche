'use strict';
const $ = id => document.getElementById(id);
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* sin almacenamiento */ } },
};
function el(tag, props = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) k === 'class' ? n.className = v : n.setAttribute(k, v);
  n.append(...kids);
  return n;
}
const en = (tag, text, cls = '') => el(tag, { lang: 'en', class: 'en ' + cls }, text);
const bo = (tag, text, cls = '') => el(tag, { lang: 'bo', class: 'bo ' + cls }, text);

const DAYS_BO = ['ཉི་མ', 'ཟླ་བ', 'མིག་དམར', 'ལྷག་པ', 'ཕུར་བུ', 'པ་སངས', 'སྤེན་པ'];
const parse = iso => new Date(iso + 'T12:00:00Z');
const dateEn = (iso, opts = { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) =>
  new Intl.DateTimeFormat('en-GB', { ...opts, timeZone: 'UTC' }).format(parse(iso));
const dateBo = iso => {
  const [y, m, d] = iso.split('-').map(Number);
  return `ཕྱི་ལོ་ ${y} ཟླ་ ${m} ཚེས་ ${d} གཟའ་${DAYS_BO[parse(iso).getUTCDay()]}།`;
};

function setLang(l) {
  if (!['both', 'en', 'bo'].includes(l)) l = 'both';
  document.body.dataset.lang = l;
  document.querySelectorAll('[data-set]').forEach(b => b.setAttribute('aria-pressed', b.dataset.set === l));
  store.set('lang', l);
}
let size = Number(store.get('size')) || 20;
function setSize(s) {
  size = Math.min(34, Math.max(16, s));
  document.documentElement.style.setProperty('--size', size + 'px');
  store.set('size', size);
}
document.querySelectorAll('[data-set]').forEach(b => b.addEventListener('click', () => setLang(b.dataset.set)));
$('smaller').addEventListener('click', () => setSize(size - 2));
$('bigger').addEventListener('click', () => setSize(size + 2));
setLang(store.get('lang') || 'both');
setSize(size);

function story(s, edition) {
  const side = (make, l, label) => {
    const d = make('div', '', 'side');
    d.append(el('h3', { lang: l }, s.title[l]), el('p', { class: 'body', lang: l }, s.text[l]));
    if (s.do) d.append(el('p', { class: 'do', lang: l }, el('b', {}, label), s.do[l]));
    d.removeAttribute('lang');
    return d;
  };
  const meta = el('p', { class: 'meta' });
  if (s.date !== edition) {
    const day = dateEn(s.date, { day: 'numeric', month: 'long' });
    meta.append(s.ongoing ? `Still important. Last news: ${day}. ` : `News from ${day}. `);
  }
  meta.append('Source: ');
  for (const x of s.sources) meta.append(el('a', { href: x.url, target: '_blank', rel: 'noopener' }, x.name));
  return el('article', {},
    el('div', { class: 'pair' }, side(en, 'en', 'What to do'), side(bo, 'bo', 'ག་རེ་གནང་དགོས་རེད།')), meta);
}
function section(id, tEn, tBo, items, edition) {
  const s = el('section', { id }, el('h2', {}, en('span', tEn), bo('span', tBo)));
  if (items.length) s.append(...items.map(i => story(i, edition)));
  else s.append(en('p', 'No big news today.', 'empty'), bo('p', 'དེ་རིང་གསར་འགྱུར་གལ་ཆེན་མི་འདུག', 'empty'));
  return s;
}
// Marca en el menú la sección que se está leyendo.
function trackSections() {
  const links = [...document.querySelectorAll('#menu a')];
  const parts = links.map(a => document.querySelector(a.hash));
  const mark = () => {
    const end = innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
    let now = 0;
    parts.forEach((p, i) => { if (p.getBoundingClientRect().top < innerHeight * .35) now = i; });
    if (end && scrollY > 0) now = parts.length - 1;
    links.forEach((a, i) => i === now ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
  };
  addEventListener('scroll', mark, { passive: true });
  addEventListener('resize', mark);
  mark();
  if (location.hash) document.querySelector('section' + location.hash)?.scrollIntoView();
}
async function json(path) {
  const r = await fetch(path, { cache: 'no-cache' });
  if (!r.ok) throw new Error(path + ': ' + r.status);
  return r.json();
}
(async () => {
  try {
    const all = await json('editions.json');
    const asked = new URLSearchParams(location.search).get('date');
    const date = all.includes(asked) ? asked : all[0];
    const e = await json(`editions/${date}.json`);
    $('date').append(en('span', dateEn(date)), bo('span', dateBo(date)));
    const out = [];
    const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Santiago' }).format(new Date());
    if (date === all[0] && date < today) {
      out.push(el('div', { class: 'notice' },
        en('div', `This is the news of ${dateEn(date)}. The new paper is not ready yet.`),
        bo('div', 'འདི་སྔོན་མའི་གསར་འགྱུར་ཡིན། གསར་འགྱུར་གསར་པ་ད་ལྟ་གྲ་སྒྲིག་བྱེད་མུས་ཡིན།')));
    }
    out.push(
      section('important', 'Most important', 'གལ་ཆེ་ཤོས།', e.important, date),
      section('chile', 'Chile', 'ཅི་ལི།', e.chile, date),
      section('world', 'World', 'འཛམ་གླིང་།', e.world, date));
    $('paper').replaceChildren(...out);
    trackSections();
    $('list').append(...all.map(d => el('li', {}, el('a', { href: '?date=' + d }, dateEn(d)))));
  } catch (err) {
    console.error(err);
    $('paper').replaceChildren(el('p', {}, 'The paper could not open. Please try again in a few minutes.'));
  }
})();
