<?php

declare(strict_types=1);

namespace cSolaR\Domain;

final readonly class Energy
{
    /** @param bool $complete false if calculated from only part of the day */
    public function __construct(public float $kwh, public bool $complete)
    {
    }
}
