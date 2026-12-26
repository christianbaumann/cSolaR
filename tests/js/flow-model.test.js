import assert from 'node:assert/strict';
import { test } from 'node:test';

import { chargeWidth, flowModel } from '../../web/public/assets/widgets/flow-model.js';

const NOW = Date.parse('2026-07-01T16:40:30Z');
const TIME = '2026-07-01T16:40:00Z';

function values(fields, age = 0, time = TIME) {
  const entry = ([field, value]) => [field, { value, age, time }];

  return Object.fromEntries(Object.entries(fields).map(entry));
}

function model(fields, elapsed = 0) {
  return flowModel(fields, elapsed, NOW);
}

function nodes(fields) {
  return model(values(fields)).nodes;
}

test('power is shown in kW with two decimals, never negative', () => {
  const { solar, grid, battery } = nodes({ pv: 12340, grid: -1200, battery: -600 });

  assert.deepEqual([solar.value, grid.value, battery.value], ['12,34', '1,20', '0,60']);
});

test('grid and battery name their direction and move with it', () => {
  const out = nodes({ grid: -1200, battery: -600 });
  const back = nodes({ grid: 800, battery: 500 });

  assert.deepEqual([out.grid.word, out.grid.flow, out.battery.word, out.battery.flow],
    ['Einspeisung', 'out', 'Laden', 'out']);
  assert.deepEqual([back.grid.word, back.grid.flow, back.battery.word, back.battery.flow],
    ['Bezug', 'in', 'Entladen', 'in']);
});

test('solar flows to the house and the car takes from it', () => {
  const { solar, car, house } = nodes({ pv: 900, 'car.power': 1400, consumption: 2100 });

  assert.deepEqual([solar.flow, car.flow, house.flow], ['in', 'out', 'out']);
});

test('below 50 W nothing moves and no direction is named', () => {
  const idle = nodes({ grid: -49, battery: 12, pv: 49 });

  assert.deepEqual([idle.grid.flow, idle.grid.word, idle.battery.flow, idle.battery.word], [null, '', null, '']);
  assert.deepEqual([idle.battery.value, idle.solar.flow], ['0,01', null]);
  assert.equal(nodes({ grid: 50 }).grid.flow, 'in');
});

test('the house draws from 50 W on', () => {
  assert.equal(nodes({ consumption: 49 }).house.flow, null);
  assert.equal(nodes({ consumption: 50 }).house.flow, 'out');
});

test('the house draws nothing from old values or during a fault', () => {
  const old = { pv: { value: 900 }, consumption: { value: 500, age: 180 } };
  assert.equal(model(old).nodes.house.flow, null);
  assert.equal(nodes({ consumption: 500, faults: ['Störung (Code 0100)'] }).house.flow, null);
});

test('the car is taken out of the house, never below zero', () => {
  assert.equal(nodes({ consumption: 2100, 'car.power': 1400 }).house.value, '0,70');
  assert.equal(nodes({ consumption: 1000, 'car.power': 1400 }).house.value, '0,00');
});

test('old or unknown car power is not taken out of the house', () => {
  const old = { ...values({ consumption: 2100 }), ...values({ 'car.power': 1400 }, 121) };

  assert.equal(model(old).nodes.house.value, '2,10');
  assert.equal(nodes({ consumption: 2100 }).house.value, '2,10');
});

test('a missing value is a dash, never zero', () => {
  const { solar, house, grid, battery, car } = nodes({ 'car.power': 1400, grid: null });

  for (const node of [solar, house, grid, battery]) {
    assert.deepEqual([node.value, node.flow, node.stale], ['–', null, false]);
  }
  assert.equal(car.value, '1,40');
});

test('a value older than 120 s is grey, keeps its number and stops moving', () => {
  const old = { ...values({ pv: 900 }, 121), ...values({ grid: 800 }, 120) };
  const { solar, grid } = model(old).nodes;

  assert.deepEqual([solar.value, solar.stale, solar.flow], ['0,90', true, null]);
  assert.deepEqual([grid.stale, grid.flow], [false, 'in']);
});

test('values age with the time passed since they were read', () => {
  assert.equal(model(values({ pv: 900 }, 100), 20).status.state, 'online');
  assert.equal(model(values({ pv: 900 }, 100), 21).status.state, 'offline');
});

test('a time ahead of the server is fresh', () => {
  assert.equal(model(values({ pv: 900 }, -200)).status.state, 'online');
});

test('online shows the time of the newest house value', () => {
  const read = {
    ...values({ pv: 900 }, 40, '2026-07-01T16:39:00Z'),
    ...values({ grid: 1 }, 30),
    ...values({ 'car.power': 0 }, 0, '2026-07-01T16:40:30Z'),
  };

  assert.deepEqual(model(read).status, { state: 'online', text: 'Online · 18:40' });
});

test('without a fresh house value it is offline, whatever the car says', () => {
  const read = { ...values({ pv: 900 }, 180), ...values({ 'car.power': 1400 }) };
  const { status, nodes: shown } = model(read);

  assert.deepEqual(status, { state: 'offline', text: 'Offline · zuletzt 18:40' });
  assert.deepEqual([shown.solar.stale, shown.car.stale, shown.car.flow], [true, false, null]);
});

test('an earlier day is named with its date', () => {
  const read = values({ pv: 900 }, 90_000, '2026-06-30T16:40:00Z');

  assert.equal(model(read).status.text, 'Offline · zuletzt 30.06.2026 18:40');
});

test('without any data it is offline', () => {
  const { status, nodes: shown, fault } = model({});

  assert.deepEqual([status.text, fault, shown.car.value, shown.car.word], ['Offline', '', '–', '–']);
});

test('a fault stops all movement and leaves the values black', () => {
  const read = values({ pv: 900, faults: ['Störung (Code 0100)'] });
  const { status, fault, nodes: shown } = model(read);

  assert.deepEqual([status.state, status.text], ['fault', 'Störung · 18:40']);
  assert.equal(fault, 'Störung (Code 0100)');
  assert.deepEqual([shown.solar.flow, shown.solar.stale], [null, false]);
});

test('offline beats a fault', () => {
  const { status, fault } = model(values({ faults: ['x'] }, 121));

  assert.deepEqual([status.state, fault], ['offline', '']);
});

test('the car is charging, plugged, not plugged or unknown', () => {
  const state = (fields) => nodes(fields).car.word;

  assert.equal(state({ 'car.connected': true, 'car.charging': true }), 'Lädt');
  assert.equal(state({ 'car.connected': true, 'car.charging': false }), 'Verbunden');
  assert.equal(state({ 'car.connected': false, 'car.charging': false }), 'Nicht verbunden');
  assert.equal(state({}), '–');
});

test('charge levels are whole percent', () => {
  const { battery, car } = nodes({ battery_soc: 62.4, 'car.soc': 55, 'car.connected': true });

  assert.deepEqual([battery.level, car.level, car.dated], ['62 %', '55 %', false]);
  assert.deepEqual([nodes({}).battery.level, nodes({}).car.level], ['', '']);
});

test('the battery charge is a number, null if unknown', () => {
  const charge = (fields) => nodes(fields).battery.charge;

  assert.deepEqual([charge({ battery_soc: 62.4 }), charge({ battery_soc: 0 }), charge({ battery_soc: 100 })],
    [62.4, 0, 100]);
  assert.equal(charge({}), null);
});

test('the fill of the icon follows the charge, a low one stays visible', () => {
  assert.deepEqual([40, 100, 1].map(chargeWidth), [67.2, 168, 8]);
  assert.deepEqual([0, null].map(chargeWidth), [0, 0]);
});

test('the car level of an unplugged or silent car carries its time', () => {
  const unplugged = nodes({ 'car.soc': 55, 'car.connected': false }).car;
  const silent = model(values({ 'car.soc': 55, 'car.connected': true }, 121)).nodes.car;

  assert.deepEqual([unplugged.level, unplugged.dated], ['55 % · 18:40', true]);
  assert.deepEqual([silent.level, silent.levelStale], ['55 % · 18:40', true]);
});

test('an old house value is not reduced by fresh car power', () => {
  const read = { ...values({ consumption: 2100 }, 121), ...values({ 'car.power': 11000 }) };

  assert.equal(model(read).nodes.house.value, '2,10');
});

test('an empty fault list is no fault', () => {
  assert.equal(model(values({ pv: 900, faults: [] })).status.state, 'online');
});

test('a fault stays until an empty fault list arrives', () => {
  const read = { ...values({ pv: 900 }), ...values({ faults: ['x'] }, 600, '2026-07-01T16:30:00Z') };
  const { status, fault } = model(read);

  assert.deepEqual([status.state, fault], ['fault', 'x']);
});

test('the car stays out of the house when both grow old together', () => {
  const read = values({ consumption: 2100, 'car.power': 1400 }, 121);

  assert.equal(model(read).nodes.house.value, '0,70');
});

test('two old values of different times are not subtracted', () => {
  const read = {
    ...values({ consumption: 2100 }, 600, '2026-07-01T16:30:00Z'),
    ...values({ 'car.power': 1400 }, 121),
  };

  assert.equal(model(read).nodes.house.value, '2,10');
});

test('nodes give signed watts, the house without the car', () => {
  const shown = nodes({ pv: 900, grid: -1200, battery: 500, consumption: 2100, 'car.power': 1400 });

  assert.deepEqual(['solar', 'house', 'car', 'battery', 'grid'].map((name) => shown[name].watts),
    [900, 700, 1400, 500, -1200]);
});

test('unknown, old or faulty values give no watts', () => {
  function watts(read) {
    return Object.values(model(read).nodes).map((node) => node.watts);
  }

  assert.deepEqual(watts({}), [null, null, null, null, null]);
  assert.equal(model({ ...values({ pv: 900 }, 121), ...values({ grid: 800 }) }).nodes.solar.watts, null);
  assert.deepEqual(watts(values({ pv: 900, grid: 800, faults: ['x'] })), [null, null, null, null, null]);
});
