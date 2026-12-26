import assert from 'node:assert/strict';
import { test } from 'node:test';

import { sankeyGeometry } from '../../web/public/assets/flow/sankey-bands.js';

const IDLE = { solar: 0, house: 0, car: 0, battery: 0, grid: 0 };
const HEIGHTS = { solar: 60, house: 60, car: 60, battery: 75, grid: 60 };

function geometry(watts, words = {}) {
  const entries = Object.entries({ ...IDLE, ...watts });
  const nodes = Object.fromEntries(entries.map(([name, power]) => [name, { watts: power, word: words[name] ?? '' }]));

  return sankeyGeometry(nodes, HEIGHTS);
}

const DAY = { solar: 5210, house: 760, car: 1400, battery: -1300, grid: -1750 };

test('the width of a band is proportional to its power', () => {
  const { bands } = geometry(DAY);
  const perWatt = bands.map((band) => band.width / band.watts);

  assert.equal(bands.length, 4);
  for (const ratio of perWatt) assert.ok(Math.abs(ratio - perWatt[0]) < 1e-9);
});

test('a small flow keeps the visible minimum', () => {
  const { bands } = geometry({ solar: 100_000, house: 60, grid: -99_940 });

  assert.equal(bands.find((band) => band.to === 'house').width, 4);
});

test('a bar is as high as the bands that leave or reach it', () => {
  const { bands, nodes } = geometry(DAY);

  assert.equal(nodes.solar.bar.height, bands.reduce((sum, band) => sum + band.width, 0));
  assert.equal(nodes.car.bar.height, bands.find((band) => band.to === 'car').width);
});

function sides({ nodes }) {
  return Object.fromEntries(Object.entries(nodes).map(([name, node]) => [name, node.side]));
}

test('supplying battery and grid stand left, the others right', () => {
  const night = geometry({ house: 600, battery: 400, grid: 200 }, { battery: 'Entladen', grid: 'Bezug' });
  const day = geometry(DAY, { battery: 'Laden', grid: 'Einspeisung' });
  assert.deepEqual(sides(night), { solar: 'left', house: 'right', car: 'right', battery: 'left', grid: 'left' });
  assert.deepEqual(sides(day), { solar: 'left', house: 'right', car: 'right', battery: 'right', grid: 'right' });
});

test('labels of one side do not overlap and lie within the picture', () => {
  const { height, nodes } = geometry({ solar: 100_200, house: 60, car: 60, battery: -80, grid: -100_000 });
  const right = ['house', 'car', 'battery', 'grid'];

  for (const [index, name] of right.entries()) {
    const bottom = nodes[name].top + HEIGHTS[name];
    assert.ok(bottom <= (nodes[right[index + 1]]?.top ?? height));
  }
  assert.ok(nodes.house.top >= 0);
});

test('an unknown battery leaves every node and no band', () => {
  const { bands, nodes } = geometry({ solar: 900, house: 500, battery: null });

  assert.deepEqual(bands, []);
  assert.equal(Object.keys(nodes).length, 5);
});
