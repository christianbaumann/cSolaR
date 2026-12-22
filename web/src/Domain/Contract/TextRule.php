<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\InvalidPayload;

/** @implements Rule<string> */
final readonly class TextRule implements Rule
{
    public function __construct(private int $maxLength)
    {
    }

    public function check(mixed $value): string
    {
        // Counts characters, not bytes, without needing mbstring.
        if (!is_string($value) || preg_match('/\A.{0,' . $this->maxLength . '}\z/su', $value) !== 1) {
            throw new InvalidPayload('not a short text');
        }

        return $value;
    }
}
