import assert from 'node:assert/strict';
import { test } from 'node:test';

import { splitPower } from '../../web/public/assets/lib/flow-split.js';

const IDLE = { solar: 0, house: 0, car: 0, battery: 0, grid: 0 };

function paths(watts) {
  const entries = Object.entries({ ...IDLE, ...watts });

  return splitPower(Object.fromEntries(entries.map(([name, power]) => [name, { watts: power }])));
}

function split(watts) {
  return paths(watts).map((path) => `${path.from}>${path.to} ${path.watts}`);
}

test('solar supplies house, car, battery and grid in this order', () => {
  assert.deepEqual(split({ solar: 5210, house: 760, car: 1400, battery: -1300, grid: -1750 }),
    ['solar>house 760', 'solar>car 1400', 'solar>battery 1300', 'solar>grid 1750']);
  assert.deepEqual(split({ solar: 1000, house: 760, car: 1400, grid: 1160 }),
    ['solar>house 760', 'solar>car 240', 'grid>car 1160']);
});

test('battery supplies before the grid', () => {
  assert.deepEqual(split({ house: 600, car: 500, battery: 700, grid: 400 }),
    ['battery>house 600', 'battery>car 100', 'grid>car 400']);
});

test('the grid charges the battery and the battery feeds the grid', () => {
  assert.deepEqual(split({ house: 600, battery: -2000, grid: 2600 }), ['grid>house 600', 'grid>battery 2000']);
  assert.deepEqual(split({ house: 600, battery: 2000, grid: -1400 }), ['battery>house 600', 'battery>grid 1400']);
});

test('the paths of a node add up to its value', () => {
  const watts = { solar: 3000, house: 900, car: 1400, battery: 800, grid: -1500 };
  function total(end, name) {
    return paths(watts).filter((path) => path[end] === name).reduce((sum, path) => sum + path.watts, 0);
  }

  assert.deepEqual(['solar', 'battery'].map((name) => total('from', name)), [3000, 800]);
  assert.deepEqual(['house', 'car', 'grid'].map((name) => total('to', name)), [900, 1400, 1500]);
});

test('a path below 50 W is not drawn', () => {
  assert.deepEqual(split({ solar: 949, house: 900, grid: 30 }), ['solar>house 900']);
  assert.deepEqual(split({ solar: 950, house: 900, grid: -50 }), ['solar>house 900', 'solar>grid 50']);
});

test('without solar, house, battery or grid there are no paths', () => {
  for (const name of ['solar', 'house', 'battery', 'grid']) {
    assert.deepEqual(split({ solar: 900, house: 500, battery: -200, grid: -200, [name]: null }), [], name);
  }
});

test('an unknown car has no path of its own', () => {
  assert.deepEqual(split({ solar: 900, house: 900, car: null }), ['solar>house 900']);
});
