<?php

declare(strict_types=1);

use cSolaR\View\FlowLayout;
use cSolaR\View\FlowMarkup;

return new FlowLayout('Ring', 10, static fn (): string => '<div class="flow-ring"></div><div class="flow-spokes"></div>'
    . FlowMarkup::link('car', 'down', 'out') . FlowMarkup::node('car')
    . FlowMarkup::link('solar', 'across', 'out') . FlowMarkup::node('solar')
    . FlowMarkup::node('house')
    . FlowMarkup::link('grid', 'across', 'in') . FlowMarkup::node('grid')
    . FlowMarkup::link('battery', 'down', 'in') . FlowMarkup::node('battery'));
