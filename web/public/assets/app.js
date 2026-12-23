import { nextTheme, readTheme, saveTheme, themeLabel } from './lib/theme.js';

const storage = () => localStorage;
const root = document.documentElement;
const button = document.getElementById('theme-toggle');
let theme = readTheme(storage);

// The bar of an installed app follows the page, not the device.
function paintBrowserBar() {
  const background = getComputedStyle(root).getPropertyValue('--bg').trim();
  for (const meta of document.querySelectorAll('meta[name="theme-color"]')) meta.content = background;
}

// Charts listen for csolar:theme to pick up the new colours.
function show(shown) {
  if (shown === 'auto') delete root.dataset.theme;
  else root.dataset.theme = shown;
  button?.setAttribute('aria-label', `Farbschema: ${themeLabel(shown)}`);
  button?.setAttribute('title', `Farbschema: ${themeLabel(shown)}`);
  paintBrowserBar();
  document.dispatchEvent(new Event('csolar:theme'));
}

button?.addEventListener('click', () => {
  theme = nextTheme(theme);
  saveTheme(theme, storage);
  show(theme);
});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => show(theme));
// Paper is white, whatever the screen shows.
addEventListener('beforeprint', () => show('light'));
addEventListener('afterprint', () => show(theme));
// A page restored from the back/forward cache could outlive the login.
addEventListener('pageshow', (event) => event.persisted && location.reload());
navigator.serviceWorker?.register('sw.js').catch((error) => console.warn('No service worker', error));
show(theme);
