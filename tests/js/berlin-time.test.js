import assert from 'node:assert/strict';
import { test } from 'node:test';

process.env.TZ = 'America/New_York';
const { addDays, germanDate, slots, timeZone, today } = await import('../../web/public/assets/lib/berlin-time.js');

const at = (instant) => new Date(instant).toISOString().slice(0, 16);

test('a day runs from Berlin midnight to midnight in 5-minute slots', () => {
  const day = slots('2026-06-21', '2026-06-21');

  assert.equal(day.length, 288);
  assert.deepEqual([at(day[0]), at(day.at(-1))], ['2026-06-20T22:00', '2026-06-21T21:55']);
});

test('the days of the clock changes have 23 and 25 hours', () => {
  assert.equal(slots('2026-03-29', '2026-03-29').length, 276);
  assert.equal(slots('2026-10-25', '2026-10-25').length, 300);
  assert.equal(slots('2026-10-24', '2026-10-25').length, 588);
});

test('the repeated hour differs by its zone only', () => {
  const zones = slots('2026-10-25', '2026-10-25').slice(24, 48).map(timeZone);

  assert.deepEqual([zones[0], zones[11], zones[12], zones[23]], ['MESZ', 'MESZ', 'MEZ', 'MEZ']);
});

test('today is the date in Berlin', () => {
  assert.equal(today(Date.parse('2026-06-20T22:30:00Z')), '2026-06-21');
  assert.equal(today(Date.parse('2026-12-31T22:30:00Z')), '2026-12-31');
});

test('dates are counted and written without regard to the zone', () => {
  assert.equal(addDays('2026-03-01', -1), '2026-02-28');
  assert.equal(addDays('2026-12-31', 1), '2027-01-01');
  assert.equal(germanDate('2026-06-01'), '01.06.2026');
});
