import { expect } from '@playwright/test';

import { Given, Then } from './fixtures.js';
import { picture, send } from './flow.js';

// The node of a path by its name.
const NODES = { Solar: 'solar', Haus: 'house', Auto: 'car', Batterie: 'battery', Netz: 'grid' };

function pathOf(path) {
  return path.split('>').map((name) => NODES[name]).join('>');
}

function dotsOn(page, path) {
  return picture(page).locator(`.direct-dots[data-path="${pathOf(path)}"]`);
}

Given('the house had just sent these watts', async ({ request, account }, table) => {
  const { solar, consumption, battery, grid, car } = table.hashes()[0];
  const power = Number(car);
  await send(request, account, {
    pv: Number(solar),
    consumption: Number(consumption),
    battery: Number(battery),
    grid: Number(grid),
    car: { connected: true, charging: power > 0, power },
  });
});

// Runs in the browser: whether the path reaches the circle of the node at `share` of its length.
const touches = (dots, { share, name }) => {
  const point = dots.getPointAtLength(share * dots.getTotalLength()).matrixTransform(dots.getScreenCTM());
  const circle = dots.closest('.flow-picture').querySelector(`.flow-node[data-node="${name}"] .flow-circle`);
  const box = circle.getBoundingClientRect();

  return Math.hypot(point.x - box.x - box.width / 2, point.y - box.y - box.height / 2) < box.width / 2;
};

// Runs in the browser: a negative offset moves the dashes towards the end of the path.
const forwards = (dots) => {
  const [animation] = dots.getAnimations();
  animation.pause();
  animation.currentTime = animation.effect.getTiming().duration / 4;

  return parseFloat(dots.ownerDocument.defaultView.getComputedStyle(dots).strokeDashoffset) < 0;
};

// A straight vertical or horizontal path has no box, so Playwright would call it hidden.
const expectShown = (dots) => expect(dots).toHaveCSS('visibility', 'visible');

async function expectRunning(dots) {
  await expectShown(dots);
  const [from, to] = (await dots.getAttribute('data-path')).split('>');
  expect(await dots.evaluate(touches, { share: 0, name: from })).toBe(true);
  expect(await dots.evaluate(touches, { share: 1, name: to })).toBe(true);
  expect(await dots.evaluate(forwards)).toBe(true);
}

Then('dots will run on exactly the paths {string}', async ({ page }, list) => {
  const paths = list.split(', ').map(pathOf).sort();
  const running = picture(page).locator('.direct-dots[data-flow]');
  await expect.poll(async () => (await running.evaluateAll((all) => all.map((dots) => dots.dataset.path))).sort())
    .toEqual(paths);
  for (const dots of await running.all()) await expectRunning(dots);
});

Then('the dots on {string} will stand still', async ({ page }, path) => {
  await expectShown(dotsOn(page, path));
  expect(await dotsOn(page, path).evaluate((dots) => dots.getAnimations().length)).toBe(0);
});

const PATHS = 10;
// Five values, the words of grid, battery and car, and the car's old charge level.
const TEXTS = 5 + 3 + 1;
const BOXES = '.flow-power, .flow-word, .flow-level.dated';

// Runs in the browser: the value and word boxes which show a text.
function boxesOf(elements) {
  return elements
    .map((element) => ({ text: element.textContent.trim(), ...element.getBoundingClientRect().toJSON() }))
    .filter(({ text, width }) => text && width);
}

// Runs in the browser: every 2px of each path on the screen, and how far a dot reaches from there.
function coursesOf(paths) {
  return paths.map((path) => {
    const { x, y, width } = path.ownerSVGElement.getBoundingClientRect();
    const scale = width / path.ownerSVGElement.viewBox.baseVal.width;
    const points = Array.from({ length: Math.ceil(path.getTotalLength() / 2) + 1 }, (_, step) => {
      const at = path.getPointAtLength(Math.min(step * 2, path.getTotalLength()));

      return { x: x + at.x * scale, y: y + at.y * scale };
    });

    return { name: path.dataset.path, points, reach: 3.5 * scale };
  });
}

function covers(box, reach, point) {
  return point.x > box.left - reach && point.x < box.right + reach
    && point.y > box.top - reach && point.y < box.bottom + reach;
}

function passingBehind(courses, boxes) {
  return courses.flatMap(({ name, points, reach }) => boxes
    .filter((box) => points.some((point) => covers(box, reach, point)))
    .map((box) => `${name} behind ${box.text}`));
}

Then('no path of the flow picture will pass behind a value or word', async ({ page }) => {
  const paths = picture(page).locator('.direct-dots');
  await expect(paths).toHaveCount(PATHS);
  const boxes = await picture(page).locator(BOXES).evaluateAll(boxesOf);
  expect(boxes).toHaveLength(TEXTS);
  expect(passingBehind(await paths.evaluateAll(coursesOf), boxes)).toEqual([]);
});
