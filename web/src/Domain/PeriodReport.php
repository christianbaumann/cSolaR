<?php

declare(strict_types=1);

namespace cSolaR\Domain;

/**
 * The bars of a period and their sums. Both add up the unrounded values of the days and round once,
 * so a sum can differ from the total of the rounded bars. Null means unknown.
 */
final class PeriodReport
{
    private const array SERIES = [
        'generated' => null,
        'self_consumed' => null,
        'fed_in' => null,
        'consumption' => null,
        'grid_draw' => null,
    ];

    private const int DECIMALS = 1;

    /**
     * @param array<string, array<string, ?Energy>> $days per date
     * @param list<string> $gaps the dates with missing data
     * @return array{bars: list<array{key: string, values: array<string, ?float>, gaps: int}>,
     *     sums: array<string, ?float>}
     */
    public static function of(Period $period, array $days, array $gaps): array
    {
        $daily = array_map(self::values(...), $days);
        $values = self::byBar($period, $daily);
        $missed = array_count_values(array_map($period->key(...), $gaps));
        $bars = array_map(static fn (string $key): array => [
            'key' => $key,
            'values' => self::sum($values[$key] ?? []),
            'gaps' => $missed[$key] ?? 0,
        ], $period->keys());

        return ['bars' => $bars, 'sums' => self::sum($daily)];
    }

    /**
     * @param array<string, array<string, ?float>> $days per date
     * @return array<string, list<array<string, ?float>>> per bar
     */
    private static function byBar(Period $period, array $days): array
    {
        $bars = [];
        foreach ($days as $date => $values) {
            $bars[$period->key($date)][] = $values;
        }

        return $bars;
    }

    /**
     * @param array<string, ?Energy> $energies
     * @return array<string, ?float>
     */
    private static function values(array $energies): array
    {
        $pv = $energies['pv_kwh']?->kwh;
        $fedIn = $energies['feed_in_kwh']?->kwh;

        return [
            'generated' => $pv,
            'self_consumed' => $pv === null || $fedIn === null ? null : max(0.0, $pv - $fedIn),
            'fed_in' => $fedIn,
            'consumption' => $energies['consumption_kwh']?->kwh,
            'grid_draw' => $energies['grid_draw_kwh']?->kwh,
        ];
    }

    /**
     * @param array<array<string, ?float>> $rows
     * @return array<string, ?float> per series, over the rows that know it
     */
    private static function sum(array $rows): array
    {
        $sums = self::SERIES;
        foreach (array_keys($sums) as $series) {
            $known = array_filter(array_column($rows, $series), is_float(...));
            $sums[$series] = $known === [] ? null : round(array_sum($known), self::DECIMALS);
        }

        return $sums;
    }
}
