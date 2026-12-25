// Runs in the page before its script. It holds time and chance still, and tells what the page looks like and what it is in.
// The page is not changed: what it calls (clock, timers, frames, chance) is replaced under it. Time moves only in __still.run(ms).
// The browser's own animation clock is stopped by front.py (playback rate 0); an animation that follows the scroll is left alone.
// From apcanario/rdr tests/front/still.js at db0bd61, less the audio, the canvas and the phone. `state` and `marks` are of this site.
(() => {
  const frame = window.requestAnimationFrame.bind(window), real = window.setTimeout.bind(window);
  let t = 0, ids = 0, seed = 1;
  const epoch = Date.UTC(2026, 0, 1), queue = new Map(), log = [], Real = Date;
  const say = (kind, what) => log.push([kind, what]);
  const add = (fn, at, every, args) => { queue.set(++ids, { fn, at, every, args }); return ids; };
  const wait = ms => Math.max(1, Number(ms) || 0);
  window.setTimeout = (fn, ms, ...args) => add(fn, t + wait(ms), 0, args);
  window.setInterval = (fn, ms, ...args) => add(fn, t + wait(ms), wait(ms), args);
  window.requestAnimationFrame = fn => add(fn, (Math.floor(t / 16) + 1) * 16, 0);
  window.clearTimeout = window.clearInterval = window.cancelAnimationFrame = id => { queue.delete(id); };
  window.Date = class extends Real { constructor(...a) { super(...(a.length ? a : [epoch + t])); } static now() { return epoch + t; } };
  performance.now = () => t;
  Math.random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  // To take a picture the browser can make the window 1 by 1 px for a moment. No visitor does that: the page does not hear of it
  let photo = false;
  window.addEventListener('resize', e => { if (photo) e.stopImmediatePropagation(); }, true);

  // ---- names: the id, or the place under the nearest id ----
  function name(el) {
    if (!el || el === document.documentElement || el === document.body) return el?.localName ?? 'nothing';
    if (el.id) return '#' + el.id;
    return el.parentElement ? `${name(el.parentElement)}/${[...el.parentElement.children].indexOf(el)}` : el.localName;
  }

  // ---- what the page asks the browser to scroll. show() is for the test itself ----
  const go = window.scrollTo.bind(window), into = Element.prototype.scrollIntoView;
  // A smooth scroll that the page asks for can begin some frames late on a slow machine. `aim`: where it goes to. calm() waits for it, or the page is read before it moves,
  // with the pointer still on what goes away from under it
  let aim = null;
  const goes = (how, y) => { aim = how?.behavior === 'smooth' ? y : null; };
  const under = () => aim !== null && Math.abs(scrollY - Math.max(0, Math.min(aim, document.documentElement.scrollHeight - innerHeight))) > 1;
  window.scrollTo = (...a) => { goes(a[0], a[0]?.top); say('scroll', typeof a[0] === 'object' ? `to ${Math.round(a[0].top)}, ${a[0].behavior}` : a.join()); go(...a); };
  Element.prototype.scrollIntoView = function (how) { const r = this.getBoundingClientRect(); goes(how, scrollY + r.top + r.height / 2 - innerHeight / 2); say('scroll', `${name(this)} into view ${JSON.stringify(how ?? '')}`); into.call(this, how); };
  // The top bar is where it is: a visitor taps it there.
  const show = el => { const r = el.getBoundingClientRect(); if (el.closest('.nav') && r.top >= 0 && r.bottom <= innerHeight) return; if (r.top < 70 || r.bottom > innerHeight - 10) into.call(el, { block: 'center', behavior: 'instant' }); };

  // ---- motion: each transition and animation stands at the time that run() gives it ----
  const seen = new Map();
  const words = a => { const x = a.effect.getTiming(), forever = x.iterations === Infinity;
    return `${name(a.effect.target)}${a.effect.pseudoElement ?? ''} ${a.transitionProperty ?? a.animationName} ${x.duration}ms${x.delay ? ` after ${x.delay}ms` : ''} ${x.easing}${forever ? ' for ever' : ''}`; };
  function adopt() { for (const a of document.getAnimations()) if (!seen.has(a) && a.timeline === document.timeline) { a.pause(); a.currentTime = 0; seen.set(a, 0); say('motion', words(a)); } }
  // One that has ended and fills forwards is drawn as it was some frames before, with the clock at 0: it is let go, and the element has its own look
  function move(ms) { for (const [a, at] of [...seen]) { const end = a.effect ? a.effect.getComputedTiming().endTime : 0;
    if (a.playState === 'idle' || a.playState === 'finished') seen.delete(a);
    else if (at + ms >= end) { seen.delete(a); a.finish(); if (a instanceof CSSAnimation) a.effect.updateTiming({ fill: 'backwards' }); } else { seen.set(a, at + ms); a.currentTime = at + ms; } } }
  // `.tile` has a transition, and the class `js` moves it: if the browser painted before the script ran, that move is seen, else not. It is chance, so it is over here.
  addEventListener('DOMContentLoaded', () => { for (const a of document.getAnimations()) if (a instanceof CSSTransition) a.finish(); });
  // An observer tells on real time what is in view. It begins when all is loaded, and Back has put the page to its old place: before, the line above would end its motion,
  // and a link to a product has not yet gone to its place. calm() waits for the first word of each.
  const Sight = window.IntersectionObserver; let held = [], unheard = 0;
  window.IntersectionObserver = class extends Sight {
    constructor(tell, how) { const all = new Set(); super((entries, self) => { for (const e of entries) if (all.delete(e.target)) unheard--; tell(entries, self); }, how); this.all = all; }
    observe(el) { if (!this.all.has(el)) { this.all.add(el); unheard++; } if (held) held.push(() => this.all.has(el) && super.observe(el)); else super.observe(el); }
    unobserve(el) { if (this.all.delete(el)) unheard--; super.unobserve(el); }
  };
  addEventListener('load', async () => { await document.fonts.ready; await frames(); await frames(); const all = held; held = null; for (const go of all) go(); });
  // A picture that the page changes comes on real time, and time stands still until it is there: the line of the test is quick. The page can wait for its `load`.
  // So what shows before the file is there is not seen here: the slow line of tools/motion-test.py holds that
  const source = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src'), coming = new Set();
  Object.defineProperty(HTMLImageElement.prototype, 'src', { ...source, set(v) { coming.add(this); source.set.call(this, v); } });
  for (const end of ['load', 'error']) document.addEventListener(end, e => coming.delete(e.target), true);
  const arrive = async () => { for (let i = 0; i < 400 && coming.size; i++) await new Promise(done => real(done, 5)); coming.clear(); await turn(); };
  const turn = async () => { for (let i = 0; i < 12; i++) await null; };
  async function timers(ms) {
    const end = t + ms;
    for (;;) { let id, next;
      for (const [k, v] of queue) if (v.at <= end && (!next || v.at < next.at)) { id = k; next = v; }
      if (!next) break;
      t = Math.max(t, next.at); if (next.every) next.at = t + next.every; else queue.delete(id);
      next.fn(...(next.args ?? [t])); await turn(); }
    t = end;
  }
  async function run(ms) { // in small steps, so that an effect that begins on the way has its right age
    await turn(); adopt();
    for (let left = ms; left > 0;) { const step = Math.min(left, 20); await timers(step); if (coming.size) await arrive(); move(step); await turn(); adopt(); left -= step; }
  }
  // What the browser does by itself comes on real time: a smooth scroll, a picture, an observer. Wait for the end of it.
  const frames = () => new Promise(done => frame(() => frame(done)));
  const waits = () => unheard > 0 || document.fonts.status !== 'loaded' || [...document.images].some(i => !i.complete && (i.loading !== 'lazy' || near(i)));
  const near = i => { const r = i.getBoundingClientRect(); return i.checkVisibility() && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth; };
  async function calm() {
    let at = '', same = 0, late = 0; // 60 frames with no move: it does not come, for the visitor or the browser ended it
    for (let i = 0; i < 400 && same < 3; i++) { await new Promise(done => frame(done)); const now = `${scrollX} ${scrollY} ${document.querySelector('dialog')?.scrollTop} ${waits()}`; late = now === at ? late + 1 : 0; same = now === at && !waits() && (late > 60 || !under()) ? same + 1 : 0; at = now; }
    aim = null;
    await new Promise(done => real(done, 0)); await turn(); adopt();
  }
  // Calm, and then once more when the page itself did something in it
  async function rest() { for (let i = 0; i < 4; i++) { const y = scrollY, n = log.length + queue.size; await calm(); await run(0); if (y === scrollY && n === log.length + queue.size) break; } }
  // Every picture that has a box is there and is drawn
  async function pictures() { for (const i of document.images) if (i.checkVisibility()) { i.loading = 'eager'; if (!i.complete) await new Promise(done => { i.addEventListener('load', done); i.addEventListener('error', done); }); if (!i.naturalWidth) say('error', `no picture ${i.src}`); } await frames(); }

  // ---- what the page looks like: every computed value of every element, its box, its words, where it leads ----
  let list; const SKIP = /^(--.*|margin-(left|right|inline-start|inline-end)|frame-sizing|margin-trim|position-visibility|text-decoration-inset|background-blend-mode)$/;
  const lead = el => ['href', 'src', 'srcset', 'sizes', 'alt', 'rel', 'target', 'title', 'loading', 'width', 'height'].filter(a => el.hasAttribute(a) && !(a === 'loading')).map(a => ` [${a} ${el.getAttribute(a).slice(0, 300)}]`).join('');
  function look() {
    const values = new Map(), styles = new Map(), at = (map, v) => { if (!map.has(v)) map.set(v, map.size); return map.get(v); };
    list ??= [...getComputedStyle(document.body)].filter(p => !SKIP.test(p)).sort();
    // A layer (::before, ::after) in an element that stands in a text line: each version of the browser measures it in its own way. Its size is not told; the picture has it
    const SIZE = /^(width|height|inline-size|block-size|perspective-origin|transform-origin)$/;
    const all = (s, inline) => at(styles, list.map(p => at(values, inline && SIZE.test(p) ? 'in a line' : s.getPropertyValue(p))).join()), out = {};
    for (const el of [document.documentElement, document.body, ...document.body.querySelectorAll('*:not(script, script *)')]) {
      const s = getComputedStyle(el), r = el.getBoundingClientRect(), key = name(el);
      out[key] = [el.localName, [r.x, r.y, r.width, r.height, el.scrollTop, el.scrollHeight].map(v => +v.toFixed(2)).join(' '), [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.data.trim()).join('|') + lead(el), all(s)];
      for (const p of ['::before', '::after', '::backdrop', '::marker']) {
        if (p === '::backdrop' && !el.matches(':modal') || p === '::marker' && s.display !== 'list-item') continue;
        const q = getComputedStyle(el, p); if (/before|after/.test(p) && q.content === 'none') continue;
        out[key + p] = [p, '', q.content, all(q, s.display === 'inline' && q.position === 'absolute')];
      }
    }
    out.html[2] = [...document.head.querySelectorAll('title, meta, link')].map(m => m.outerHTML).join(' ');
    return { list, values: [...values.keys()], styles: [...styles.keys()], out };
  }

  // ---- what the page is in, in the words of a person. Read from what shows and from ARIA: it says the same when a class gets another name ----
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], shows = el => !!el && el.checkVisibility({ visibilityProperty: true });
  const few = l => l.join(' + ') || '-', file = u => (u ?? '').split('/').pop(), tall = s => { const el = $(s); return el ? String(Math.round(el.getBoundingClientRect().height)) : 'none'; };
  const on = el => ['aria-current', 'aria-checked'].some(a => el.getAttribute(a) === 'true');
  function state() {
    const a = document.activeElement, dialog = $('dialog'), product = $$('article').find(shows), out = {};
    out.address = `${history.length} ${location.pathname.split('/').pop()}${location.hash}`; out['page at'] = String(Math.round(scrollY));
    out.product = product ? `${product.querySelector('h2').textContent}, ${product.id}` : '-'; out['product box'] = tall('.sheet');
    out['product at'] = product ? String(Math.round(product.getBoundingClientRect().top)) : '-'; out['bar at'] = String(Math.round($('.nav').getBoundingClientRect().top));
    out['open tiles'] = few($$('.tile button').filter(b => b.getAttribute('aria-expanded') === 'true').map(b => b.querySelector('.tile__name').textContent));
    out['tile words'] = few($$('.tile .open').map(o => o.checkVisibility({ opacityProperty: true }) ? `${getComputedStyle(o, '::before').content.replace(/none|"/g, '')}${o.innerText}` : 'none'));
    if (product) { const i = product.querySelector('figure img'), now = [...product.querySelectorAll('.thumbs button')]; out.picture = `${file(i.getAttribute('src'))} "${i.alt}" to ${file(product.querySelector('figure').closest('a').getAttribute('href'))}, opacity ${(+getComputedStyle(i).opacity).toFixed(2)}, at ${getComputedStyle(i).objectPosition}`; out['chosen small picture'] = few(now.map((b, n) => on(b) ? n + 1 : 0).filter(Boolean)); }
    out.gallery = dialog.matches(':modal') ? `${dialog.querySelector('h2').textContent}, ${dialog.querySelectorAll('li a').length} pictures, at ${dialog.scrollTop}` : '-';
    out['page scrolls'] = getComputedStyle(document.documentElement).overflowY;
    out.more = `${$('#compromisso .link-btn')?.innerText}, ${tall('.more')} high, opacity ${(+getComputedStyle($('.more')).opacity).toFixed(2)}`;
    const link = $('.nav__list a'), spot = link.getBoundingClientRect(), top = document.elementFromPoint(spot.x + 9, spot.y + spot.height / 2);
    out.menu = `${shows($('#nav-menu')) ? `shows${top && !link.contains(top) ? ', behind the page' : ''}` : '-'}, ${shows($('.nav__toggle')) ? $('.nav__toggle').innerText : 'no button'}`;
    out.section = few($$('.nav__link').filter(on).map(l => l.textContent)); out.dot = getComputedStyle($('.nav__dot')).transform; out.progress = getComputedStyle($('.progress')).transform;
    out.numbers = few($$('[data-settle]').map(e => e.textContent)); out['still to come'] = String($$('[data-reveal]').filter(e => getComputedStyle(e).opacity !== '1').length);
    out['lit panels'] = few($$('.panel').filter(p => shows(p) && getComputedStyle(p).getPropertyValue('--tick') !== getComputedStyle(document.documentElement).getPropertyValue('--tick')).map(name));
    out.focus = a && a !== document.body ? `${name(a)}${a.matches(':focus-visible') ? ' (ring)' : ''}` : 'nothing';
    return out;
  }
  window.__still = { show, to: y => { aim = null; go({ top: y, behavior: 'instant' }); }, run, rest, pictures, frames, look, state, name, photo: on => { photo = on; }, log: () => log.splice(0) };
  addEventListener('error', e => say('error', e.message)); addEventListener('unhandledrejection', e => say('error', String(e.reason)));
})();
