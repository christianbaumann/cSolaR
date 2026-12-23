// What the statistics show for one period of api/stats.php: texts and bar lengths, no DOM.
import { formatNumber, formatTime } from '../lib/format.js';

const UNKNOWN = '–';
const WHOLE_FROM = 1000;
const RATIOS = ['autarky', 'self_consumption'];
const AMOUNTS = {
  generated_kwh: 'kWh',
  fed_in_kwh: 'kWh',
  self_consumed_kwh: 'kWh',
  co2_kg: 'kg',
};

export function statsModel(period) {
  const ratios = RATIOS.map((key) => [key, ratio(period[key])]);
  const amounts = Object.entries(AMOUNTS).map(([key, unit]) => [key, amount(period[key], unit)]);

  return {
    texts: Object.fromEntries([...ratios, ...amounts]),
    bars: Object.fromEntries(RATIOS.map((key) => [key, period[key] ?? 0])),
    note: note(period),
  };
}

function ratio(value) {
  return Number.isFinite(value) ? `${formatNumber(value)} %` : UNKNOWN;
}

// One decimal below a thousand; rounded first, so that "1.000,0" never shows.
function amount(value, unit) {
  if (!Number.isFinite(value)) return UNKNOWN;
  const decimals = Math.round(value * 10) / 10 >= WHOLE_FROM ? 0 : 1;

  return `${formatNumber(value, decimals)} ${unit}`;
}

// Only today is dated.
function note({ until, gaps }) {
  const parts = [];
  if (until) parts.push(`Stand ${formatTime(until)}`);
  if (gaps) parts.push('Daten lückenhaft');

  return parts.join(' · ');
}
