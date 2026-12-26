<?php

// Key => label. The keys are those of api/stats.php.
$statsRatios = ['autarky' => 'Autarkie', 'self_consumption' => 'Eigenverbrauch'];
$statsAmounts = [
    'generated_kwh' => 'Erzeugt',
    'self_consumed_kwh' => 'Selbst verbraucht',
    'grid_draw_kwh' => 'Netzbezug',
    'fed_in_kwh' => 'Eingespeist',
    'consumption_kwh' => 'Verbraucht',
];
?>
<div class="stats-periods card" role="group" aria-label="Zeitraum">
    <button type="button" data-period="today" aria-pressed="true">Heute</button>
    <button type="button" data-period="month" aria-pressed="false">Monat</button>
    <button type="button" data-period="total" aria-pressed="false">Gesamt</button>
</div>
<dl class="stats-ratios card">
<?php foreach ($statsRatios as $statsKey => $statsLabel) : ?>
    <div>
        <dt><?= $statsLabel ?></dt>
        <dd class="stats-track" aria-hidden="true"><span data-bar="<?= $statsKey ?>"></span></dd>
        <dd data-text="<?= $statsKey ?>">–</dd>
    </div>
<?php endforeach ?>
</dl>
<dl class="stats-amounts">
<?php foreach ($statsAmounts as $statsKey => $statsLabel) : ?>
    <div class="card">
        <dt><?= $statsLabel ?></dt>
        <dd data-text="<?= $statsKey ?>">–</dd>
    </div>
<?php endforeach ?>
</dl>
<p class="stats-note" role="status"></p>
