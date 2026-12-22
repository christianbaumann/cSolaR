<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\InvalidPayload;

/** @implements Rule<string> */
final class DateRule implements Rule
{
    public function check(mixed $value): string
    {
        $pattern = '/\A(20\d{2})-(\d{2})-(\d{2})\z/';
        if (!is_string($value) || preg_match($pattern, $value, $parts) !== 1) {
            throw new InvalidPayload('not a date');
        }
        if (!checkdate((int) $parts[2], (int) $parts[3], (int) $parts[1])) {
            throw new InvalidPayload('no such date');
        }

        return $value;
    }
}
