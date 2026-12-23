import assert from 'node:assert/strict';
import { test } from 'node:test';

import { latestOnly } from '../../web/public/assets/lib/latest.js';

test('an answer that arrives after a newer request is dropped', async () => {
  const answers = [];
  const settle = [];
  const ask = latestOnly(
    () => new Promise((resolve) => settle.push(resolve)),
    (answer) => answers.push(answer),
  );

  const older = ask();
  const newer = ask();
  settle[1]('newer');
  settle[0]('older');
  await Promise.all([older, newer]);

  assert.deepEqual(answers, ['newer']);
});
