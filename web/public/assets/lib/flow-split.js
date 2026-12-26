// Which source supplies which consumer, estimated from the totals: no DOM.
export const DEADBAND_WATTS = 50;

// Without one of these a path would rest on an assumed 0. An unknown car is part of the house.
const REQUIRED = ['solar', 'house', 'battery', 'grid'];

/**
 * Solar supplies the house, the car, the battery and the grid in this order; battery and grid cover
 * the rest. `nodes` carry `watts`, battery and grid signed (negative = charging, feed-in), null if
 * unknown.
 *
 * @returns {{from: string, to: string, watts: number}[]}
 */
export function splitPower(nodes) {
  if (REQUIRED.some((name) => nodes[name].watts === null)) return [];
  const { solar, house, car, battery, grid } = Object.fromEntries(
    Object.entries(nodes).map(([name, node]) => [name, node.watts ?? 0]),
  );
  const sources = [['solar', solar], ['battery', battery], ['grid', grid]].map(([name, left]) => ({ name, left }));
  const consumers = [['house', house], ['car', car], ['battery', -battery], ['grid', -grid]];

  return consumers.flatMap(([to, wanted]) => supply(sources, to, wanted));
}

// Takes what `to` wants from the sources, in their order.
function supply(sources, to, wanted) {
  const paths = [];
  let missing = wanted;
  for (const source of sources) {
    const watts = Math.min(source.left, missing);
    if (watts <= 0) continue;
    source.left -= watts;
    missing -= watts;
    if (watts >= DEADBAND_WATTS) paths.push({ from: source.name, to, watts });
  }

  return paths;
}
