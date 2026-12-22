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

    /** Twelve 5-minute intervals per hour, 1000 W per kW. */
    private const int WATT_INTERVALS_PER_KWH = 12_000;

    /**
     * @param array<mixed> $stored the day's row
     * @param list<array<mixed>> $buckets the day's rows
     * @return array<string, ?Energy> null means unknown
     */
    public static function of(BerlinDay $day, array $stored, array $buckets): array
    {
        $energies = [];
        foreach (self::SOURCES as $field => [$source, $sign]) {
            $value = $stored[$field] ?? null;
            $energies[$field] = is_float($value)
                ? new Energy($value, true)
                : self::derive(array_column($buckets, $source), $sign, $day->intervals());
        }

        return $energies;
    }

    /** @param array<mixed> $watts */
    private static function derive(array $watts, int $sign, int $intervals): ?Energy
    {
        $known = array_filter($watts, is_float(...));
        if ($known === []) {
            return null;
        }
        $counted = array_map(static fn (float $value): float => max(0.0, $sign * $value), $known);

        return new Energy(array_sum($counted) / self::WATT_INTERVALS_PER_KWH, count($known) === $intervals);
    }
}
