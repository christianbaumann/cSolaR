const LOCALE = 'de-DE';
const UNKNOWN = '–';
function berlin(parts) {
  return new Intl.DateTimeFormat(LOCALE, { timeZone: 'Europe/Berlin', ...parts });
}
const TIME = berlin({ hour: '2-digit', minute: '2-digit' });
const DATE = berlin({ day: '2-digit', month: '2-digit', year: 'numeric' });

// null would read as 1970, so only text and milliseconds count.
function formatInstant(format, instant) {
  const date = new Date(instant ?? Number.NaN);

  return Number.isNaN(date.getTime()) ? UNKNOWN : format.format(date);
}

export function formatNumber(value, decimals = 0) {
  if (!Number.isFinite(value)) return UNKNOWN;

  const digits = { minimumFractionDigits: decimals, maximumFractionDigits: decimals };

  return value.toLocaleString(LOCALE, { ...digits, signDisplay: 'negative' });
}

export function formatTime(instant) {
  return formatInstant(TIME, instant);
}

export function formatDate(instant) {
  return formatInstant(DATE, instant);
}
