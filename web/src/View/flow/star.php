<?php

declare(strict_types=1);

use cSolaR\View\FlowLayout;
use cSolaR\View\FlowMarkup;

return new FlowLayout('Stern', 20, static fn (): string => '<div class="flow-spokes"></div>'
    . FlowMarkup::link('solar', 'down', 'out') . FlowMarkup::node('solar')
    . FlowMarkup::link('grid', 'across', 'out') . FlowMarkup::node('grid')
    . FlowMarkup::node('house')
    . FlowMarkup::link('battery', 'across', 'in') . FlowMarkup::node('battery')
    . FlowMarkup::link('car', 'down', 'in') . FlowMarkup::node('car'));
