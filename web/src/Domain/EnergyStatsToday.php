<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use DateTimeImmutable;
use DateTimeZone;

/** The running day, calculated from its 5-minute averages only. */
final readonly class EnergyStatsToday
{
    private const int INTERVAL_SECONDS = 300;

    /** The collector needs a moment to deliver: younger intervals are not missed yet. */
    private const int DELIVERY_SECONDS = 600;

    /** @param array<string, ?Energy> $energies */
    private function __construct(public array $energies, public bool $gap, public ?string $until)
    {
    }

    /**
     * @param list<array<mixed>> $buckets today's rows in UTC, ordered by time
     * @param bool $recorded whether anything was ever stored; before that nothing is missing
     */
    public static function of(DateTimeImmutable $now, array $buckets, bool $recorded): self
    {
        $day = BerlinDay::at($now);
        $energies = DayEnergy::of($day, [], $buckets);

        return new self($energies, $recorded && self::isGap($day, $now, $buckets), self::until($buckets));
    }

    /** @param list<array<mixed>> $buckets */
    private static function isGap(BerlinDay $day, DateTimeImmutable $now, array $buckets): bool
    {
        $cutoff = $now->getTimestamp() - self::DELIVERY_SECONDS;
        $expected = max(0, intdiv($cutoff - $day->start->getTimestamp(), self::INTERVAL_SECONDS));
        $due = array_filter($buckets, static fn (array $row): bool => self::end($row) <= $cutoff);

        return $expected > 0 && DayEnergy::hasGap(DayEnergy::of($day, [], array_values($due), $expected));
    }

    /** @param list<array<mixed>> $buckets */
    private static function until(array $buckets): ?string
    {
        $newest = $buckets === [] ? null : self::end($buckets[array_key_last($buckets)]);

        return $newest === null ? null : gmdate('Y-m-d\TH:i:s\Z', $newest);
    }

    /** @param array<mixed> $row */
    private static function end(array $row): int
    {
        $time = is_string($row['time'] ?? null) ? $row['time'] : '';

        return (new DateTimeImmutable($time, new DateTimeZone('UTC')))->getTimestamp() + self::INTERVAL_SECONDS;
    }
}
