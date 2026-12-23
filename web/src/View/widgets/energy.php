<div class="energy report card" data-state="loading">
<h2>Energie</h2>
<div class="report-controls" role="group" aria-label="Zeitraum">
<button type="button" data-period="today">Heute</button>
<button type="button" data-period="yesterday">Gestern</button>
<button type="button" data-period="week">Woche</button>
<button type="button" data-period="month">Monat</button>
<button type="button" data-period="year">Jahr</button>
<button type="button" data-period="last7">Letzte 7 Tage</button>
<button type="button" data-period="total">Gesamt</button>
</div>
<div class="energy-step">
<button type="button" data-step="1" aria-label="Zurück" aria-disabled="true">‹</button>
<p class="report-date"></p>
<button type="button" data-step="-1" aria-label="Weiter" aria-disabled="true">›</button>
</div>
<fieldset class="report-series"><legend class="visually-hidden">Werte</legend></fieldset>
<dl class="energy-sums"></dl>
<p class="report-message" role="status"></p>
<div class="report-chart" role="img"></div>
<p class="report-note"></p>
<div class="report-export">
<button type="button" data-export="csv" disabled>CSV</button>
<button type="button" data-export="png" disabled>PNG</button>
<button type="button" data-export="print" disabled>Drucken / PDF</button>
</div>
</div>
