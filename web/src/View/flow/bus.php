<?php

declare(strict_types=1);

use cSolaR\View\FlowLayout;
use cSolaR\View\FlowMarkup;

return new FlowLayout('Sammelschiene', 50, static fn (): string => '<div class="flow-wires"></div>'
    . '<div class="flow-bus"></div>'
    . FlowMarkup::link('solar', 'down', 'out') . FlowMarkup::node('solar')
    . FlowMarkup::link('grid', 'down', 'out') . FlowMarkup::node('grid')
    . FlowMarkup::link('house', 'down', 'in') . FlowMarkup::node('house')
    . FlowMarkup::link('battery', 'down', 'in') . FlowMarkup::node('battery')
    . FlowMarkup::link('car', 'down', 'in') . FlowMarkup::node('car'));
