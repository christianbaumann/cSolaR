<?php

declare(strict_types=1);

namespace cSolaR\View;

use Closure;

/** What a file of web/src/View/flow/ returns. Its file name is the layout's id. */
final readonly class FlowLayout
{
    /**
     * @param int $position in the list of the settings, lowest first
     * @param Closure(): string $markup the content of the picture
     */
    public function __construct(public string $name, public int $position, public Closure $markup)
    {
    }
}
