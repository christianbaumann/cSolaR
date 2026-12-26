// Where the Sankey picture draws its nodes, bars and bands: px, no DOM.
import { splitPower } from '../lib/flow-split.js';

// All bands together, unless the minimum of the small ones adds to it.
const BAND_SPACE = 220;
const MIN_BAND = 4;
const GAP = 12;
export const BAR_WIDTH = 8;
export const BAR_LEFT = { left: 106, right: 206 };

// The order of splitPower, so that the bands cross as little as possible.
const SIDES = { left: ['solar', 'battery', 'grid'], right: ['house', 'car', 'battery', 'grid'] };
// The words of flow-model.js; they stay with old values, the flow does not.
const SUPPLYING = ['Entladen', 'Bezug'];

function sum(numbers) {
  return numbers.reduce((total, number) => total + number, 0);
}

function sideOf(name, { word }) {
  if (name === 'solar' || SUPPLYING.includes(word)) return 'left';

  return 'right';
}

function widthsOf(paths) {
  const total = sum(paths.map((path) => path.watts));

  return paths.map((path) => ({ ...path, width: Math.max(MIN_BAND, (path.watts * BAND_SPACE) / total) }));
}

// The nodes of one side with the space each one needs: its label, or its bar if that is higher.
function column(side, nodes, heights, bands) {
  return SIDES[side]
    .filter((name) => sideOf(name, nodes[name]) === side)
    .map((name) => {
      const bar = sum(bands.filter((band) => band.from === name || band.to === name).map((band) => band.width));

      return { name, side, label: heights[name], bar, slot: Math.max(heights[name], bar) };
    });
}

function heightOf(slots) {
  return sum(slots.map((slot) => slot.slot)) + GAP * (slots.length - 1);
}

// Stacks the slots from `start` down; label and bar stand in the middle of their slot.
function place(slots, start) {
  let top = start;

  return slots.map(({ name, side, label, bar, slot }) => {
    const placed = [name, { side, top: top + (slot - label) / 2, bar: { top: top + (slot - bar) / 2, height: bar } }];
    top += slot + GAP;

    return placed;
  });
}

// A ribbon of the same height at both ends, from the bar of the source to the bar of the consumer.
function ribbon(from, to, width) {
  const [x1, x2] = [BAR_LEFT.left + BAR_WIDTH, BAR_LEFT.right];
  const middle = (x1 + x2) / 2;

  return `M${x1} ${from}C${middle} ${from} ${middle} ${to} ${x2} ${to}v${width}`
    + `C${middle} ${to + width} ${middle} ${from + width} ${x1} ${from + width}Z`;
}

function drawn(bands, nodes) {
  const used = {};
  function next(name) {
    return nodes[name].bar.top + (used[name] ?? 0);
  }

  return bands.map((band) => {
    const d = ribbon(next(band.from), next(band.to), band.width);
    for (const name of [band.from, band.to]) used[name] = (used[name] ?? 0) + band.width;

    return { ...band, d };
  });
}

/** `nodes` as flowModel gives them, `heights` the px each node's label needs. */
export function sankeyGeometry(nodes, heights) {
  const bands = widthsOf(splitPower(nodes));
  const columns = Object.keys(SIDES).map((side) => column(side, nodes, heights, bands));
  const height = Math.max(...columns.map(heightOf));
  const placed = Object.fromEntries(columns.flatMap((slots) => place(slots, (height - heightOf(slots)) / 2)));

  return { height, nodes: placed, bands: drawn(bands, placed) };
}
