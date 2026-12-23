import assert from 'node:assert/strict';
import { test } from 'node:test';

import { printOnly } from '../../web/public/assets/lib/print.js';

function classes() {
  const names = new Set();

  return { names, add: (name) => names.add(name), remove: (name) => names.delete(name) };
}

test('only the marked section is printed, and only this once', () => {
  const view = new EventTarget();
  const body = { classList: classes() };
  const section = { classList: classes(), ownerDocument: { body, defaultView: view } };
  const marked = () => [...body.classList.names, ...section.classList.names];
  let printed;
  view.print = () => (printed = marked());

  printOnly(section);
  view.dispatchEvent(new Event('afterprint'));

  assert.deepEqual(printed, ['print-one', 'printed']);
  assert.deepEqual(marked(), []);
});
