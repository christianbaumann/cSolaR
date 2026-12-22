<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use DateTimeImmutable;

final readonly class LiveSnapshot
{
    /**
     * @param array<mixed> $house inverter values, status and totals in one level
     * @param array<mixed> $car
     */
    private function __construct(
        public DateTimeImmutable $time,
        public array $house,
        public array $car,
    ) {
    }

    /** @param array<mixed> $live checked fields */
    public static function of(DateTimeImmutable $time, array $live): self
    {
        $house = array_intersect_key($live, array_flip(Fields::MEASURED))
            + self::part($live, 'status') + self::part($live, 'totals');

        return new self($time, $house, self::part($live, 'car'));
    }

    /**
     * @param array<mixed> $live
     * @return array<mixed>
     */
    private static function part(array $live, string $name): array
    {
        $part = $live[$name] ?? [];

        return is_array($part) ? $part : [];
    }
}
