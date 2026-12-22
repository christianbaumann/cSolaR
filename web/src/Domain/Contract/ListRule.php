<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\InvalidPayload;

/**
 * @template T
 * @implements Rule<list<T>>
 */
final readonly class ListRule implements Rule
{
    /** @param Rule<T> $item */
    public function __construct(private Rule $item, private int $maxItems)
    {
    }

    public function check(mixed $value): array
    {
        // JSON objects decode to stdClass, so an array is always a JSON array.
        if (!is_array($value) || count($value) > $this->maxItems) {
            throw new InvalidPayload('not a list of allowed size');
        }

        return array_values(array_map($this->item->check(...), $value));
    }
}
