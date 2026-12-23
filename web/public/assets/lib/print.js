/** Prints one section of the page; the print rules of `.print-one` hide the rest. */
export function printOnly(section) {
  const { body, defaultView: view } = section.ownerDocument;
  body.classList.add('print-one');
  section.classList.add('printed');
  function unmark() {
    body.classList.remove('print-one');
    section.classList.remove('printed');
  }
  view.addEventListener('afterprint', unmark, { once: true });
  view.print();
}
