<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\DayEnergy;
use cSolaR\Domain\Energy;
use cSolaR\Domain\EnergyStatsToday;
use DateTimeImmutable;
use PDO;

final readonly class DayEnergyReader
{
    /** Berlin's days start on a full UTC hour, so hours add up to them. Per field: count and watts. */
    private const string HOURS = "SELECT DATE_FORMAT(time, '%Y-%m-%d %H:00:00') AS start,"
        . ' COUNT(pv) AS pv_kwh_known, SUM(GREATEST(pv, 0)) AS pv_kwh,'
        . ' COUNT(grid) AS feed_in_kwh_known, SUM(GREATEST(-grid, 0)) AS feed_in_kwh,'
        . ' COUNT(consumption) AS consumption_kwh_known, SUM(GREATEST(consumption, 0)) AS consumption_kwh,'
        . ' COUNT(grid) AS grid_draw_kwh_known, SUM(GREATEST(grid, 0)) AS grid_draw_kwh,'
        . ' COUNT(external) AS external_kwh_known, SUM(GREATEST(external, 0)) AS external_kwh'
        . ' FROM buckets WHERE time >= ? AND time < ? GROUP BY start';

    private const array FIELDS = ['pv_kwh', 'feed_in_kwh', 'consumption_kwh', 'grid_draw_kwh', 'external_kwh'];

    public function __construct(private PDO $pdo)
    {
    }

    /** @return array<string, ?Energy> per daily energy field */
    public function read(BerlinDay $day): array
    {
        $stored = $this->rows('SELECT * FROM days WHERE date = ?', [$day->date]);
        $buckets = $this->rows(
            'SELECT pv, grid, consumption, external FROM buckets WHERE time >= ? AND time < ?',
            [UtcTime::format($day->start), UtcTime::format($day->end)],
        );

        return DayEnergy::of($day, $stored[0] ?? [], $buckets);
    }

    /** @return array<string, array<string, ?Energy>> per date from the first to the last one */
    public function range(string $from, string $to): array
    {
        $stored = array_column($this->rows('SELECT * FROM days WHERE date BETWEEN ? AND ?', [$from, $to]), null, 'date');
        $totals = $this->totals(new BerlinDay($from), new BerlinDay($to));
        $days = [];
        for ($day = new DateTimeImmutable($from); $day->format('Y-m-d') <= $to; $day = $day->modify('+1 day')) {
            $date = $day->format('Y-m-d');
            $intervals = (new BerlinDay($date))->intervals();
            $days[$date] = DayEnergy::ofTotals($stored[$date] ?? [], $totals[$date] ?? [], $intervals);
        }

        return $days;
    }

    /** The running day, from its intervals only. */
    public function today(DateTimeImmutable $now, bool $recorded): EnergyStatsToday
    {
        $day = BerlinDay::at($now);
        $buckets = $this->rows(
            'SELECT time, pv, grid, consumption FROM buckets WHERE time >= ? AND time < ? ORDER BY time',
            [UtcTime::format($day->start), UtcTime::format($day->end)],
        );

        return EnergyStatsToday::of($now, $buckets, $recorded);
    }

    /** The earliest date anything is stored for. */
    public function firstRecord(): ?string
    {
        $row = $this->rows('SELECT (SELECT MIN(date) FROM days) AS day, (SELECT MIN(time) FROM buckets) AS time', [])[0];
        $dates = array_filter([
            is_string($row['day']) ? $row['day'] : null,
            is_string($row['time']) ? BerlinDay::at(new DateTimeImmutable("{$row['time']} UTC"))->date : null,
        ]);

        return $dates === [] ? null : min($dates);
    }

    /** @return array<string, array<string, array{int, float}>> per date and field */
    private function totals(BerlinDay $from, BerlinDay $to): array
    {
        $totals = [];
        foreach ($this->rows(self::HOURS, [UtcTime::format($from->start), UtcTime::format($to->end)]) as $hour) {
            /** @var array{start: string} $hour */
            $date = BerlinDay::at(new DateTimeImmutable("{$hour['start']} UTC"))->date;
            $totals[$date] = self::add($totals[$date] ?? [], $hour);
        }

        return $totals;
    }

    /**
     * @param array<string, array{int, float}> $totals
     * @param array<mixed> $hour
     * @return array<string, array{int, float}>
     */
    private static function add(array $totals, array $hour): array
    {
        foreach (self::FIELDS as $field) {
            /** @var array<string, int|float|null> $hour */
            [$known, $watts] = $totals[$field] ?? [0, 0.0];
            $totals[$field] = [$known + (int) $hour["{$field}_known"], $watts + (float) $hour[$field]];
        }

        return $totals;
    }

    /**
     * @param list<string> $values
     * @return list<array<mixed>>
     */
    private function rows(string $sql, array $values): array
    {
        $statement = $this->pdo->prepare($sql);
        $statement->execute($values);

        return array_values(array_filter($statement->fetchAll(), is_array(...)));
    }
}
