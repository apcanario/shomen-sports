// Tiles: buttons, each opens its panel in one place of the page that all of them share. One is open at a time, or none.
// The row of tiles stays whole: the panel comes after all of them, and not under its own button as in an accordion.
import { all, define, isControlled, isOff, named, partOf, redrawn, send, set, sync } from './core.js';

const TILE = '[data-el="tile"]';
const isOpen = tile => tile.getAttribute('aria-expanded') === 'true';
const valueOf = tile => tile.getAttribute('value') || tile.getAttribute('aria-controls');
const panelOf = (tile, root) => root.getElementById(tile?.getAttribute('aria-controls'));

// by: 'tile', 'close' or 'key'. A panel that closes gives the focus to its tile
function turn(el, tile, root, by) {
  const value = valueOf(tile), open = !isOpen(tile), id = el.id, focused = !open || tile === root.activeElement;
  const go = send(el, { value, open, item: tile, by });
  if (redrawn(el, tile, id, root, focused, now => all(now, TILE).find(t => valueOf(t) === value))) return;
  if (go) {
    for (const other of all(el, TILE)) set(other, 'aria-expanded', open && other === tile);
    sync(el);
  }
  if (!open && (go || isControlled(el))) tile.focus();
}

define('tiles', {
  sync(el, root) {
    const tiles = all(el, TILE), open = tiles.find(isOpen), shown = panelOf(open, root);
    for (const tile of tiles) {
      set(tile, 'aria-expanded', tile === open);
      const panel = panelOf(tile, root);
      if (panel && panel.hidden !== (panel !== shown)) panel.hidden = panel !== shown;
    }
    named(el, 'place')?.toggleAttribute('data-open', !!open);
  },
  on: {
    click(e, root) {
      const el = partOf(e, 'tiles'), tile = el && e.target.closest(TILE);
      if (tile) return isOff(tile) ? undefined : turn(el, tile, root, 'tile');
      // a sheet or a toast in the panel has a close button of its own
      const close = el && e.target.closest('[data-el="close"]'), open = close && all(el, TILE).find(isOpen);
      if (open && close.closest('[data-part="sheet"], [data-part="toast"], [data-part="tiles"]') === el) turn(el, open, root, 'close');
    },
    // Escape closes from anywhere on the page: the panel can be long, and the focus can be on none of it. First the one that has the focus
    keydown(e, root) {
      if (e.key !== 'Escape' || e.defaultPrevented || root.querySelector('dialog[open]')) return;
      const parts = all(root, '[data-part="tiles"]').filter(el => all(el, TILE).some(isOpen)), el = parts.find(p => p.contains(root.activeElement)) ?? parts[0];
      if (el) turn(el, all(el, TILE).find(isOpen), root, 'key');
    },
  },
});
