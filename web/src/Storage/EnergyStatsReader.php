<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\Energy;
use cSolaR\Domain\EnergyStats;
use DateTimeImmutable;
use PDO;

final readonly class EnergyStatsReader
{
    public function __construct(private PDO $pdo)
    {
    }

    /** @return array<string, array<string, mixed>> per period */
    public function read(DateTimeImmutable $now): array
    {
        $reader = new DayEnergyReader($this->pdo);
        $first = $reader->firstRecord();
        $today = $reader->today($now, $first !== null);

        return EnergyStats::of($today, $this->finishedDays(BerlinDay::at($now), $first), $this->totals($now));
    }

    /**
     * The days of today's month before today, from the first recorded one on.
     *
     * @return list<array<string, ?Energy>>
     */
    private function finishedDays(BerlinDay $today, ?string $first): array
    {
        $from = max(substr($today->date, 0, 8) . '01', $first ?? $today->date);
        $yesterday = (new DateTimeImmutable($today->date))->modify('-1 day')->format('Y-m-d');

        return array_values((new DayEnergyReader($this->pdo))->range($from, $yesterday));
    }

    /** @return array<string, ?float> the inverter's lifetime counters */
    private function totals(DateTimeImmutable $now): array
    {
        $live = (new LiveReader($this->pdo))->read($now);
        $totals = [];
        foreach (['pv_kwh', 'feed_in_kwh', 'consumption_kwh', 'grid_draw_kwh'] as $field) {
            $value = $live[$field]['value'] ?? null;
            $totals[$field] = is_int($value) || is_float($value) ? (float) $value : null;
        }

        return $totals;
    }
}
