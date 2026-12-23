import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

import { nextTheme, readTheme, saveTheme, themeLabel } from '../../web/public/assets/lib/theme.js';

const stored = (value) => () => ({ getItem: () => value });
const blocked = () => {
  throw new Error('blocked');
};

test('the button cycles Auto, Hell, Dunkel', () => {
  const labels = ['auto', 'light', 'dark'].map((theme) => themeLabel(nextTheme(theme)));

  assert.deepEqual(labels, ['Hell', 'Dunkel', 'Auto']);
});

test('a stored choice is read back', () => {
  assert.equal(readTheme(stored('dark')), 'dark');
});

for (const [name, storage] of [['nothing', stored(null)], ['junk', stored('pink')], ['blocked', blocked]]) {
  test(`${name} in the storage means Auto`, () => {
    assert.equal(readTheme(storage), 'auto');
  });
}

test('saving with a blocked storage does not fail', () => {
  assert.doesNotThrow(() => saveTheme('dark', blocked));
});

function paintedTheme(localStorage) {
  const dataset = {};
  const script = readFileSync('web/public/assets/lib/theme-init.js', 'utf8');
  runInNewContext(script, { localStorage, document: { documentElement: { dataset } } });

  return dataset.theme;
}

test('the choice is applied before the first paint', () => {
  assert.equal(paintedTheme(stored('dark')()), 'dark');
  assert.equal(paintedTheme(stored('light')()), 'light');
  assert.equal(paintedTheme(stored('pink')()), undefined);
  assert.equal(paintedTheme(undefined), undefined);
});
