const KEY = 'csolar-theme';
const LABELS = { auto: 'Auto', light: 'Hell', dark: 'Dunkel' };
const THEMES = Object.keys(LABELS);

export function themeLabel(theme) {
  return LABELS[theme];
}

export function nextTheme(theme) {
  return THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length];
}

// The storage comes as a function: a browser that blocks it throws on the mere access.
export function readTheme(storage) {
  try {
    const stored = storage().getItem(KEY);
    return THEMES.includes(stored) ? stored : 'auto';
  } catch {
    return 'auto';
  }
}

export function saveTheme(theme, storage) {
  try {
    storage().setItem(KEY, theme);
  } catch {
    // Blocked storage: the choice lasts as long as the page.
  }
}
