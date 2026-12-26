<?php

declare(strict_types=1);

use cSolaR\View\FlowLayout;
use cSolaR\View\FlowMarkup;

// The bands are drawn by assets/flow/sankey.js.
return new FlowLayout('Sankey', 40, static fn (): string => '<svg class="sankey-bands" aria-hidden="true"></svg>'
    . implode('', array_map(FlowMarkup::node(...), ['solar', 'house', 'car', 'battery', 'grid'])));
