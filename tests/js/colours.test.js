import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const CSS = readFileSync(new URL('../../web/public/assets/app.css', import.meta.url), 'utf8');
const READABLE = 3;

// The declarations of every rule that sets the card colour: light first, then both dark blocks.
const themes = [...CSS.matchAll(/\{([^{}]*--card:[^{}]*)\}/g)].map(([, body]) =>
  Object.fromEntries([...body.matchAll(/--([\w-]+):\s*(#[0-9a-f]+);/g)].map(([, name, value]) => [name, value])));

function luminance(hex) {
  const full = hex.length === 4 ? hex.replace(/[0-9a-f]/g, '$&$&') : hex;
  const [r, g, b] = [1, 3, 5].map((at) => {
    const share = parseInt(full.slice(at, at + 2), 16) / 255;

    return share <= 0.04045 ? share / 12.92 : ((share + 0.055) / 1.055) ** 2.4;
  });

  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(one, other) {
  const [high, low] = [luminance(one), luminance(other)].sort((a, b) => b - a);

  return (high + 0.05) / (low + 0.05);
}

test('both dark blocks set the same colours', () => {
  assert.equal(themes.length, 3);
  assert.deepEqual(themes[1], themes[2]);
});

test('consumption and charge level are readable on the dark card', () => {
  const [, dark] = themes;

  for (const name of ['house', 'soc']) {
    assert.ok(contrast(dark[name], dark.card) >= READABLE, `--${name} ${dark[name]}`);
  }
});
