<?php

declare(strict_types=1);

namespace cSolaR\Domain;

/**
 * Energy, ratios and CO2 of today, this month and the inverter's lifetime.
 * A day is a value per daily energy field; null means unknown.
 */
final class EnergyStats
{
    public const int CO2_GRAMS_PER_KWH = 344;

    private const int GRAMS_PER_KG = 1000;

    /**
     * @param list<array<string, ?Energy>> $past the finished days of this month
     * @param array<string, ?float> $totals the lifetime counters
     * @return array<string, array<string, mixed>> per period
     */
    public static function of(EnergyStatsToday $today, array $past, array $totals): array
    {
        $now = self::values($today->energies);
        $month = [...array_map(self::values(...), $past), $now];
        $monthGaps = $today->gap || array_filter($past, DayEnergy::hasGap(...)) !== [];

        return [
            'today' => self::figures([$now]) + ['gaps' => $today->gap, 'until' => $today->until],
            'month' => self::figures($month) + ['gaps' => $monthGaps],
            'total' => self::figures([$totals]),
        ];
    }

    /**
     * @param list<array<string, ?float>> $days
     * @return array<string, ?float> ratios in percent
     */
    public static function figures(array $days): array
    {
        [$pv, $selfConsumed] = self::share($days, 'pv_kwh', 'feed_in_kwh');
        [$consumption, $ownSupply] = self::share($days, 'consumption_kwh', 'grid_draw_kwh');

        return self::generation(self::sum(array_column($days, 'pv_kwh'))) + [
            'fed_in_kwh' => self::sum(array_column($days, 'feed_in_kwh')),
            'self_consumed_kwh' => $selfConsumed,
            'autarky' => self::percent($ownSupply, $consumption),
            'self_consumption' => self::percent($selfConsumed, $pv),
        ];
    }

    /** @return array<string, ?float> */
    private static function generation(?float $kwh): array
    {
        $co2 = $kwh === null ? null : $kwh * self::CO2_GRAMS_PER_KWH / self::GRAMS_PER_KG;

        return ['generated_kwh' => $kwh, 'co2_kg' => $co2];
    }

    /**
     * @param array<string, ?Energy> $energies
     * @return array<string, ?float>
     */
    private static function values(array $energies): array
    {
        return array_map(static fn (?Energy $energy): ?float => $energy?->kwh, $energies);
    }

    /**
     * The whole and what is left of it without the part, over the days that know both.
     *
     * @param list<array<string, ?float>> $days
     * @return array{?float, ?float}
     */
    private static function share(array $days, string $whole, string $part): array
    {
        $known = array_filter($days, static fn (array $day): bool => isset($day[$whole], $day[$part]));
        $total = self::sum(array_column($known, $whole));
        $rest = $total === null ? null : max(0.0, $total - self::sum(array_column($known, $part)));

        return [$total, $rest];
    }

    /** @param array<?float> $values */
    private static function sum(array $values): ?float
    {
        $known = array_filter($values, is_float(...));

        return $known === [] ? null : (float) array_sum($known);
    }

    private static function percent(?float $part, ?float $whole): ?float
    {
        if ($part === null || $whole === null || $whole <= 0.0) {
            return null;
        }

        return min(100.0, $part / $whole * 100);
    }
}
