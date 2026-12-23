import assert from 'node:assert/strict';
import { test } from 'node:test';

import { ApiError, getJson } from '../../web/public/assets/lib/api.js';

function browser(status, body = {}) {
  const sent = [];
  const fetch = async (url) => {
    sent.push(url);
    return { status, ok: status < 300, json: async () => body };
  };

  return { fetch, sent, location: { assigned: [], assign(url) { this.assigned.push(url); } } };
}

test('a read API answer is returned', async () => {
  const page = browser(200, { pv: 1 });

  assert.deepEqual(await getJson('api/live.php', page), { pv: 1 });
  assert.deepEqual(page.sent, ['api/live.php']);
});

test('an ended login leads to the login page', async () => {
  const page = browser(401);

  await assert.rejects(getJson('api/live.php', page), ApiError);
  assert.deepEqual(page.location.assigned, ['login.php']);
});

test('any other failure is an error that keeps the page', async () => {
  const page = browser(500);

  await assert.rejects(getJson('api/live.php', page), { status: 500 });
  assert.deepEqual(page.location.assigned, []);
});
