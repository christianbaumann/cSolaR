// Semicolons, decimal commas and a byte order mark, as a German spreadsheet expects.
function cell(value) {
  if (typeof value === 'number') return String(value).replace('.', ',');
  // A leading quote keeps a spreadsheet from running the text as a formula.
  const text = String(value ?? '').replace(/^[=+\-@\t\r]/, "'$&");

  return /[;"\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

export function toCsv(header, rows) {
  return '﻿' + [header, ...rows].map((row) => `${row.map(cell).join(';')}\r\n`).join('');
}

function save(name, url) {
  const link = document.createElement('a');
  link.href = url;
  link.download = name;
  link.click();
}

export function downloadCsv(name, header, rows) {
  const url = URL.createObjectURL(new Blob([toCsv(header, rows)], { type: 'text/csv;charset=utf-8' }));
  save(name, url);
  setTimeout(() => URL.revokeObjectURL(url));
}

/** For a chart of createChart. */
export function downloadPng(name, chart) {
  save(name, chart.toPng());
}
