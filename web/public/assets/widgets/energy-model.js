// What the energy widget shows and exports, without the page.
import { germanDate } from '../lib/berlin-time.js';
import { formatNumber } from '../lib/format.js';

const MONTHS = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
  'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];

export const series = [
  { key: 'generated', label: 'Erzeugung', color: 'pv' },
  { key: 'self_consumed', label: 'Eigenverbrauch', color: 'battery' },
  { key: 'fed_in', label: 'Einspeisung', color: 'muted' },
  { key: 'consumption', label: 'Verbrauch', color: 'text' },
  { key: 'grid_draw', label: 'Netzbezug', color: 'grid' },
];

/** A bar's key is a date, a month ('YYYY-MM') or a year. */
export function barName(key) {
  const [year, month, day] = key.split('-');
  if (day) return germanDate(key);

  return month ? `${MONTHS[month - 1]} ${year}` : year;
}

export function shortName(key) {
  const [year, month, day] = key.split('-');
  if (day) return `${day}.${month}.`;

  return month ? MONTHS[month - 1].slice(0, 3) : year;
}

const PERIOD_TEXTS = {
  week: ({ from, to }) => `${germanDate(from)} – ${germanDate(to)}`,
  last7: ({ from, to }) => `${germanDate(from)} – ${germanDate(to)}`,
  month: ({ from }) => barName(from.slice(0, 7)),
  year: ({ from }) => from.slice(0, 4),
  total: () => 'Summe der erfassten Tage',
};

export function periodText(report) {
  return (PERIOD_TEXTS[report.period] ?? (({ from }) => germanDate(from)))(report);
}

export function gapText(unit, gaps) {
  if (!gaps) return '';
  if (unit === 'day') return 'Daten lückenhaft';

  return `${gaps} ${gaps === 1 ? 'Tag' : 'Tage'} lückenhaft`;
}

/** What the widget says below the chart; an empty period has nothing to mark. */
export function noteText(report) {
  if (!report || isEmpty(report)) return '';

  return gapText(report.unit, report.bars.reduce((sum, bar) => sum + bar.gaps, 0));
}

export function sumText(value) {
  return value === null ? formatNumber(value) : `${formatNumber(value, 1)} kWh`;
}

export function isEmpty({ sums }) {
  return series.every(({ key }) => sums[key] === null);
}

export function table({ unit, bars }, shown) {
  const header = ['Zeitraum', ...shown.map(({ label }) => `${label} (kWh)`), 'Hinweis'];
  const rows = bars.map(({ key, values, gaps }) => [
    barName(key),
    ...shown.map((one) => values[one.key]),
    gapText(unit, gaps),
  ]);

  return { header, rows };
}

export function fileName({ from, to }, extension) {
  return `energie-${from === to ? to : `${from}_${to}`}.${extension}`;
}
