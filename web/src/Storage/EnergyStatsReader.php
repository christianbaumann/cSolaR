<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\Energy;
use cSolaR\Domain\EnergyStats;
use cSolaR\Domain\EnergyStatsToday;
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
        $day = BerlinDay::at($now);
        $first = $this->firstRecord();
        $today = EnergyStatsToday::of($now, $this->buckets($day), $first !== null);

        return EnergyStats::of($today, $this->finishedDays($day, $first), $this->totals($now));
    }

    /**
     * The days of today's month before today, from the first recorded one on.
     *
     * @return list<array<string, ?Energy>>
     */
    private function finishedDays(BerlinDay $today, ?string $first): array
    {
        $reader = new DayEnergyReader($this->pdo);
        $date = max(substr($today->date, 0, 8) . '01', $first ?? $today->date);
        $days = [];
        while ($date < $today->date) {
            $days[] = $reader->read(new BerlinDay($date));
            $date = (new DateTimeImmutable($date))->modify('+1 day')->format('Y-m-d');
        }

        return $days;
    }

    /** The earliest date anything is stored for. */
    private function firstRecord(): ?string
    {
        [$day, $time] = $this->row('SELECT (SELECT MIN(date) FROM days), (SELECT MIN(time) FROM buckets)');
        $dates = array_filter([
            is_string($day) ? $day : null,
            is_string($time) ? BerlinDay::at(new DateTimeImmutable("$time UTC"))->date : null,
        ]);

        return $dates === [] ? null : min($dates);
    }

    /** @return array{mixed, mixed} */
    private function row(string $sql): array
    {
        $statement = $this->pdo->prepare($sql);
        $statement->execute();
        /** @var array{mixed, mixed} $row */
        $row = $statement->fetch(PDO::FETCH_NUM);

        return $row;
    }

    /** @return list<array<mixed>> */
    private function buckets(BerlinDay $day): array
    {
        $statement = $this->pdo->prepare(
            'SELECT time, pv, grid, consumption FROM buckets WHERE time >= ? AND time < ? ORDER BY time',
        );
        $statement->execute([UtcTime::format($day->start), UtcTime::format($day->end)]);

        return array_values(array_filter($statement->fetchAll(), is_array(...)));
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
