import { execFileSync } from 'node:child_process';

import { expect } from '@playwright/test';

import { Given, Then, When } from './fixtures.js';

// The token tests/e2e/serve.py configures.
const TOKEN = 'unused';
const MINUTE = 60_000;
const DAY = 24 * 60 * MINUTE;
const POLL_MS = 15_000;
const FIELDS = { solar: 'pv', grid: 'grid', battery: 'battery' };
const NODES = { 'the house': 'Haus', 'the grid': 'Netz', 'the battery': 'Batterie' };

const berlin = (parts) => new Intl.DateTimeFormat('de-DE', { timeZone: 'Europe/Berlin', ...parts });
const TIME = berlin({ hour: '2-digit', minute: '2-digit' });
const DATE = berlin({ day: '2-digit', month: '2-digit', year: 'numeric' });

function shownTime(date) {
  const day = DATE.format(date);

  return day === DATE.format(new Date()) ? TIME.format(date) : `${day} ${TIME.format(date)}`;
}

// Runs in the browser: how far the dots get in the first quarter of their animation.
export const heading = (element) => {
  const [animation] = element.getAnimations();
  animation.pause();
  const at = (share) => {
    animation.currentTime = share * animation.effect.getTiming().duration;

    return ['X', 'Y'].map((axis) => parseFloat(element.ownerDocument.defaultView.getComputedStyle(element)[`backgroundPosition${axis}`]));
  };
  const [from, to] = [at(0), at(0.25)];

  return to.map((position, axis) => Math.sign(position - from[axis]));
};

export const node = (page, name) => page.getByRole('group', { name, exact: true });
const status = (page) => page.locator('#header-status');
// A page holds one picture per chosen layout; only one of them is visible.
export const picture = (page) => page.locator('#widget-flow .flow-picture:visible');
const dots = (page) => page.locator('#widget-flow [data-flow]');
export function linkOf(page, name) {
  return picture(page).locator(`.flow-link[data-of="${name}"]`);
}

const centre = async (page, name) => {
  const box = await node(page, name).locator('.flow-circle').boundingBox();

  return [box.x + box.width / 2, box.y + box.height / 2];
};

// Where a dot goes on the screen: x grows to the right, y downwards.
async function direction(page, from, to) {
  const [start, end] = [await centre(page, NODES[from]), await centre(page, NODES[to])];

  return end.map((position, axis) => Math.sign(Math.round(position - start[axis])));
}

export const change = (...args) =>
  execFileSync('uv', ['run', '--locked', 'python', '-m', 'tests.e2e.change', ...args], { timeout: 20_000 });

// Remembers when the house and the car were last sent, for the expected times.
export async function send(request, account, values, ago = 0) {
  const time = new Date(Date.now() - ago).toISOString().replace(/\.\d+/, '');
  const data = { live: { time, ...values } };
  const response = await request.post('api/ingest.php', { headers: { 'X-Api-Token': TOKEN }, data });
  expect(response.status()).toBe(200);
  account[values.car ? 'carTime' : 'houseTime'] = new Date(time);
}

export async function open(page) {
  // The fake clock lets the scenarios pass minutes without waiting for them.
  await page.clock.install({ time: new Date() });
  await page.goto('./');
  await expect(status(page)).toHaveText(/line|Störung/);
}

Given('the house had just sent {int} W of solar power and {int} W of consumption',
  async ({ request, account }, pv, consumption) => send(request, account, { pv, consumption }));

Given('the house had just sent {int} W of {word} power', async ({ request, account }, watts, source) =>
  send(request, account, { [FIELDS[source]]: watts }));

Given('the house had sent {int} W of solar power {int} seconds ago', async ({ request, account }, pv, seconds) =>
  send(request, account, { pv }, seconds * 1000));

Given('the house had sent {int} W of solar power {int} minutes ago', async ({ request, account }, pv, minutes) =>
  send(request, account, { pv }, minutes * MINUTE));

Given('the car had just been charging with {int} W at {int} %', async ({ request, account }, power, soc) =>
  send(request, account, { car: { connected: true, charging: true, power, soc } }));

async function showCharge(request, account, soc, ago) {
  await send(request, account, { car: { connected: true, charging: false, power: 0, soc } }, ago);
  account.socTime = account.carTime;
}

Given('the car had shown {int} % an hour ago', async ({ request, account }, soc) =>
  showCharge(request, account, soc, 60 * MINUTE));

Given('the car had shown {int} % yesterday', async ({ request, account }, soc) =>
  showCharge(request, account, soc, DAY));

Given('the car had just been unplugged', async ({ request, account }) =>
  send(request, account, { car: { connected: false, charging: false, power: 0 } }));

Given('the inverter had just reported {string}', async ({ request, account }, fault) =>
  send(request, account, { status: { faults: [fault] } }));

Given('Anna had opened the overview', async ({ page }) => open(page));

When('Anna opens the overview', async ({ page }) => open(page));

When('the house sends {int} W of solar power', async ({ page, request, account }, pv) => {
  await page.evaluate('window.notReloaded = true');
  await send(request, account, { pv });
});

When('{int} minutes pass without new values', async ({ page }, minutes) => {
  // The website measures the age with its own clock, so the stored values move into the past.
  change('age', String(minutes * 60));
  await page.clock.runFor(POLL_MS);
});

When('the website stops answering for {int} minutes', async ({ page }, minutes) => {
  await page.route('**/api/live.php', (route) => route.abort());
  await page.clock.runFor(minutes * MINUTE);
});

When('her password is changed', async () => change('password', 'anna', 'mondblume-2026!'));

When('the overview reads the values again', async ({ page }) => page.clock.runFor(POLL_MS));

Then('{string} will show {string}', async ({ page }, name, text) => {
  await expect(node(page, name)).toContainText(text);
});

Then('{string} will show {string} within {int} seconds, without a reload', async ({ page }, name, text, seconds) => {
  await page.clock.runFor(seconds * 1000);
  await expect(node(page, name)).toContainText(text);
  expect(await page.evaluate('window.notReloaded')).toBe(true);
});

Then('{string} will show {int} % with the time it was read', async ({ page, account }, name, soc) => {
  await expect(node(page, name)).toContainText(`${soc} % · ${shownTime(account.socTime)}`);
});

Then('the status will be {string}', async ({ page }, text) => {
  await expect(status(page)).toContainText(text);
});

Then('the status will be {string} with the time of the values', async ({ page, account }, text) => {
  const separator = text.includes('·') ? ' ' : ' · ';
  await expect(status(page)).toHaveText(`${text}${separator}${shownTime(account.houseTime)}`);
});

Then('the dots will move from {} to {}', async ({ page }, from, to) => {
  const name = NODES[from === 'the house' ? to : from];
  const link = linkOf(page, name);
  await expect(link).toHaveAttribute('data-flow', from === 'the house' ? 'out' : 'in');
  await expect(link).toBeVisible();
  expect(await link.evaluate(heading)).toEqual(await direction(page, from, to));
});

const middle = (box) => box.x + box.width / 2;

Then('the number at {string} will be centred under its icon', async ({ page }, name) => {
  const icon = await node(page, name).locator('.flow-circle').boundingBox();
  const value = await node(page, name).locator('.flow-value').boundingBox();
  expect(Math.abs(middle(value) - middle(icon))).toBeLessThan(1);
});

Then('the unit at {string} will stand on the line of the number, to its right', async ({ page }, name) => {
  const value = await node(page, name).locator('.flow-value').boundingBox();
  const unit = await node(page, name).locator('.flow-unit').boundingBox();
  expect(unit.x).toBeGreaterThanOrEqual(value.x + value.width);
  expect(unit.y).toBeLessThan(value.y + value.height);
  expect(unit.y + unit.height).toBeGreaterThan(value.y);
});

Then('the dots of {string} will run without a gap from the number at {string} to the icon at {string}', async ({ page }, of, name, end) => {
  const link = linkOf(page, of);
  await expect(link).toBeVisible();
  const text = node(page, name).locator('.flow-power');
  const [dotted, number] = [await link.boundingBox(), await text.boundingBox()];
  expect(dotted.y).toBeLessThanOrEqual(number.y + number.height);
  const icon = await node(page, end).locator('.flow-circle').boundingBox();
  expect(dotted.y + dotted.height).toBeGreaterThanOrEqual(icon.y);
  // The number stays on top of the dots behind it.
  const behind = { x: middle(dotted), y: number.y + number.height / 2 };
  expect(await text.evaluate((element, { x, y }) => element.contains(element.ownerDocument.elementFromPoint(x, y)), behind)).toBe(true);
});

Then('the navigation will stay above {string} scrolled beneath it', async ({ page }, name) => {
  // A phone held sideways, so low that the node can be scrolled down to the navigation.
  await page.setViewportSize({ width: 360, height: 360 });
  const circle = node(page, name).locator('.flow-circle');
  const start = await circle.boundingBox();
  await page.setViewportSize({ width: 360, height: Math.round(start.y + start.height / 2) });
  const bar = await page.getByRole('navigation').boundingBox();
  const { y, height } = await circle.boundingBox();
  await page.evaluate(`window.scrollBy(0, ${y + height / 2 - (bar.y + bar.height / 2)})`);
  await expect.poll(async () => Math.abs((await circle.boundingBox()).y + height / 2 - (bar.y + bar.height / 2))).toBeLessThan(2);
  const box = await circle.boundingBox();
  const point = { x: middle(box), y: box.y + height / 2 };
  expect(await page.getByRole('navigation').evaluate((element, { x, y }) => element.contains(element.ownerDocument.elementFromPoint(x, y)), point)).toBe(true);
});

// Runs in the browser: what reaches past a side of the screen.
const outside = (elements) =>
  elements
    .filter((element) => {
      const { left, right } = element.getBoundingClientRect();

      return left < 0 || right > element.ownerDocument.documentElement.clientWidth;
    })
    .map((element) => `${element.className} ${element.textContent.trim()}`);

Then('the whole flow picture will fit the screen', async ({ page }) => {
  expect(await picture(page).locator('*:not(svg *)').evaluateAll(outside)).toEqual([]);
  expect(await page.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')).toBe(0);
});

Then('there will be no dots at {string}', async ({ page }, name) => {
  await expect(linkOf(page, name)).toBeHidden();
});

Then('there will be no dots', async ({ page }) => {
  await expect(dots(page)).toHaveCount(0);
});

Then('{string} will be grey', async ({ page }, name) => {
  await expect(node(page, name).locator('.flow-power')).toHaveClass(/\bstale\b/);
});

Then('{string} will not be grey', async ({ page }, name) => {
  await expect(node(page, name).locator('.flow-power')).not.toHaveClass(/\bstale\b/);
});

Then('the overview will show {string}', async ({ page }, text) => {
  await expect(page.locator('#widget-flow').getByText(text)).toBeVisible();
});

// Runs in the browser: a box for every line of every text.
const textBoxes = (root) => {
  const walker = root.ownerDocument.createTreeWalker(root, 4);
  const boxes = [];
  while (walker.nextNode()) {
    const range = root.ownerDocument.createRange();
    range.selectNodeContents(walker.currentNode);
    const text = walker.currentNode.textContent.trim();
    if (text) boxes.push(...Array.from(range.getClientRects(), (rect) => ({ text, ...rect.toJSON() })));
  }

  return boxes;
};

function crosses(one, other) {
  const apartAcross = Math.min(one.right, other.right) <= Math.max(one.left, other.left);
  const apartDown = Math.min(one.bottom, other.bottom) <= Math.max(one.top, other.top);

  return !apartAcross && !apartDown;
}

function overlaps(boxes) {
  return boxes.flatMap((one, index) => boxes.slice(index + 1)
    .filter((other) => crosses(one, other))
    .map((other) => `${one.text} / ${other.text}`));
}

Then('no text of the flow picture will overlap another', async ({ page }) => {
  expect(overlaps(await picture(page).evaluate(textBoxes))).toEqual([]);
});

// Runs in the browser: the line boxes cut to the height of the digits. A line box has room below them
// which shows nothing.
const inked = (element, boxes) => {
  const context = element.ownerDocument.createElement('canvas').getContext('2d');
  context.font = element.ownerDocument.defaultView.getComputedStyle(element).font;
  const digits = context.measureText('0123456789');

  return boxes.map((box) => {
    const baseline = box.top + digits.fontBoundingBoxAscent;

    return { ...box, top: baseline - digits.actualBoundingBoxAscent, bottom: baseline + digits.actualBoundingBoxDescent };
  });
};

// Runs in the browser: the boxes which reach the line of a round ring, its border.
function onRing(ring, boxes) {
  const { left, top, width } = ring.getBoundingClientRect();
  const radius = width / 2;
  const [x, y] = [left + radius, top + radius];
  const inner = radius - parseFloat(ring.ownerDocument.defaultView.getComputedStyle(ring).borderTopWidth);

  return boxes.filter((box) => {
    const nearest = Math.hypot(Math.max(box.left - x, 0, x - box.right), Math.max(box.top - y, 0, y - box.bottom));
    const farthest = Math.hypot(Math.max(x - box.left, box.right - x), Math.max(y - box.top, box.bottom - y));

    return nearest < radius && farthest > inner;
  });
}

Then('the ring will not cross the date of the charge level', async ({ page, account }) => {
  const ring = picture(page).locator('.flow-ring');
  const level = node(page, 'Auto').locator('.flow-level.dated');
  await expect(ring).toBeVisible();
  await expect(level).toBeVisible();
  await expect(level).toContainText(shownTime(account.socTime));
  const boxes = await level.evaluate(inked, await level.evaluate(textBoxes));
  expect(await ring.evaluate(onRing, boxes)).toEqual([]);
});
