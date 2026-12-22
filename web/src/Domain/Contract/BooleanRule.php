<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\InvalidPayload;

/** @implements Rule<bool> */
final class BooleanRule implements Rule
{
    public function check(mixed $value): bool
    {
        if (!is_bool($value)) {
            throw new InvalidPayload('not a boolean');
        }

        return $value;
    }
}
