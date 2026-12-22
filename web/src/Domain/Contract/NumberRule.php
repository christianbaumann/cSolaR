<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\InvalidPayload;

/** @implements Rule<int|float> */
final readonly class NumberRule implements Rule
{
    public function __construct(private int $minimum, private int $maximum)
    {
    }

    public function check(mixed $value): int|float
    {
        if (!is_int($value) && !is_float($value)) {
            throw new InvalidPayload('not a number');
        }
        if ($value < $this->minimum || $value > $this->maximum) {
            throw new InvalidPayload('number out of range');
        }

        return $value;
    }
}
