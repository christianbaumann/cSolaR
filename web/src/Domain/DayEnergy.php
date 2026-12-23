<?php

declare(strict_types=1);

namespace cSolaR\Domain;

/** Daily energy: the stored value, else calculated from the day's 5-minute averages. */
final class DayEnergy
{
    /** Bucket field and the sign that counts. */
    private const array SOURCES = [
        'pv_kwh' => ['pv', 1],
        'feed_in_kwh' => ['grid', -1],
        'consumption_kwh' => ['consumption', 1],
        'grid_draw_kwh' => ['grid', 1],
        'external_kwh' => ['external', 1],
    ];

    /** What the figures of a day are made of. */
    private const array BALANCE = ['pv_kwh', 'feed_in_kwh', 'consumption_kwh', 'grid_draw_kwh'];

    /** Twelve 5-minute intervals per hour, 1000 W per kW. */
    private const int WATT_INTERVALS_PER_KWH = 12_000;

    /** A day calculated from fewer of its intervals is incomplete. */
    private const int COMPLETE_PERCENT = 95;

    /**
     * @param array<mixed> $stored the day's row
     * @param list<array<mixed>> $buckets the day's rows
     * @param ?int $expected the intervals a complete calculation has, by default all of the day
     * @return array<string, ?Energy> null means unknown
     */
    public static function of(BerlinDay $day, array $stored, array $buckets, ?int $expected = null): array
    {
        return self::ofTotals($stored, self::totals($buckets), $expected ?? $day->intervals());
    }

    /**
     * The same from intervals that are added up already.
     *
     * @param array<mixed> $stored the day's row
     * @param array<string, array{int, float}> $totals per field, the known intervals and the sum of
     *     their watts that count
     * @param int $expected the intervals a complete calculation has
     * @return array<string, ?Energy> null means unknown
     */
    public static function ofTotals(array $stored, array $totals, int $expected): array
    {
        $energies = [];
        foreach (array_keys(self::SOURCES) as $field) {
            $value = $stored[$field] ?? null;
            $energies[$field] = is_float($value)
                ? new Energy($value, true)
                : self::derive($totals[$field] ?? [0, 0.0], $expected);
        }

        return $energies;
    }

    /** @param array<string, ?Energy> $energies whether data of generation, feed-in, use or draw is missing */
    public static function hasGap(array $energies): bool
    {
        $complete = static fn (string $field): bool => $energies[$field]->complete ?? false;

        return array_filter(self::BALANCE, $complete) !== self::BALANCE;
    }

    /**
     * @param list<array<mixed>> $buckets
     * @return array<string, array{int, float}>
     */
    private static function totals(array $buckets): array
    {
        $totals = [];
        foreach (self::SOURCES as $field => [$source, $sign]) {
            $known = array_filter(array_column($buckets, $source), is_float(...));
            $counted = array_map(static fn (float $value): float => max(0.0, $sign * $value), $known);
            $totals[$field] = [count($known), (float) array_sum($counted)];
        }

        return $totals;
    }

    /** @param array{int, float} $total */
    private static function derive(array $total, int $expected): ?Energy
    {
        [$known, $watts] = $total;
        if ($known === 0) {
            return null;
        }

        return new Energy($watts / self::WATT_INTERVALS_PER_KWH, $known * 100 >= $expected * self::COMPLETE_PERCENT);
    }
}
