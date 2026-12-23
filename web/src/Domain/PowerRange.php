<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use DateTimeImmutable;

/** One or two consecutive local dates as a UTC range. */
final readonly class PowerRange
{
    private function __construct(public DateTimeImmutable $start, public DateTimeImmutable $end)
    {
    }

    /** Null unless both are dates and `to` is `from` or the day after it. */
    public static function of(mixed $from, mixed $to): ?self
    {
        if (!self::isDate($from) || !self::isDate($to)) {
            return null;
        }
        $next = (new DateTimeImmutable($from))->modify('+1 day')->format('Y-m-d');

        return $to === $from || $to === $next ? new self((new BerlinDay($from))->start, (new BerlinDay($to))->end) : null;
    }

    /** @phpstan-assert-if-true string $date */
    private static function isDate(mixed $date): bool
    {
        return is_string($date)
            && preg_match('/^(\d{4})-(\d{2})-(\d{2})$/D', $date, $part) === 1
            && checkdate((int) $part[2], (int) $part[3], (int) $part[1]);
    }
}
