import { createHash } from 'node:crypto';

const FIRST_PORT = 20_000;
const PORTS = 10_000;

// The same hash of the checkout path names its test databases (tests/python/website.py).
export function webPort(checkout) {
  const hash = createHash('sha1').update(checkout).digest('hex').slice(0, 8);
  return FIRST_PORT + (Number.parseInt(hash, 16) % PORTS);
}
