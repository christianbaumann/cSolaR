<?php

use cSolaR\View\Icon;

// Node => name and icon. The house is the centre: every other node has a link to it.
$flowNodes = [
    'car' => ['Auto', 'car-profile'],
    'solar' => ['Solar', 'solar-panel'],
    'house' => ['Haus', 'house'],
    'grid' => ['Netz', 'pylon'],
    'battery' => ['Batterie', 'battery-medium'],
];
?>
<p class="flow-fault card" hidden></p>
<div class="flow-picture">
    <div class="flow-ring"></div>
    <div class="flow-spokes"></div>
<?php foreach ($flowNodes as $flowNode => [$flowName, $flowIcon]) : ?>
    <?php if ($flowNode !== 'house') : ?>
    <span class="flow-link" data-node="<?= $flowNode ?>" data-of="<?= $flowName ?>" aria-hidden="true"></span>
    <?php endif ?>
    <div class="flow-node" data-node="<?= $flowNode ?>" role="group" aria-label="<?= $flowName ?>">
        <span class="flow-circle"><?= Icon::svg($flowIcon) ?></span>
        <span class="flow-level"></span>
        <span class="flow-power"><span class="flow-value">–</span> <span class="flow-unit"></span></span>
        <span class="flow-word"></span>
    </div>
<?php endforeach ?>
</div>
