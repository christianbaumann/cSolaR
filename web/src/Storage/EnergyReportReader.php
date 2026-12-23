<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\DayEnergy;
use cSolaR\Domain\Energy;
use cSolaR\Domain\Period;
use cSolaR\Domain\PeriodReport;
use DateTimeImmutable;
use PDO;

final readonly class EnergyReportReader
{
    public function __construct(private PDO $pdo)
    {
    }

    /**
     * Finished days count from the first recorded one on, today with its intervals.
     *
     * @return array{bars: list<array{key: string, values: array<string, ?float>, gaps: int}>,
     *     sums: array<string, ?float>}
     */
    public function read(Period $period, DateTimeImmutable $now, ?string $first): array
    {
        if ($first === null) {
            return PeriodReport::of($period, [], []);
        }
        [$days, $gaps] = $this->finished($period, BerlinDay::at($now)->date, $first);

        return PeriodReport::of($period, ...$this->withToday($period, $now, $days, $gaps));
    }

    /** @return array{array<string, array<string, ?Energy>>, list<string>} the days and those with a gap */
    private function finished(Period $period, string $today, string $first): array
    {
        $yesterday = (new DateTimeImmutable($today))->modify('-1 day')->format('Y-m-d');
        $from = max($period->from, $first);
        $days = (new DayEnergyReader($this->pdo))->range($from, min($period->to, $yesterday));

        return [$days, array_keys(array_filter($days, DayEnergy::hasGap(...)))];
    }

    /**
     * @param array<string, array<string, ?Energy>> $days
     * @param list<string> $gaps
     * @return array{array<string, array<string, ?Energy>>, list<string>}
     */
    private function withToday(Period $period, DateTimeImmutable $now, array $days, array $gaps): array
    {
        $today = BerlinDay::at($now)->date;
        if ($period->from <= $today && $today <= $period->to) {
            $running = (new DayEnergyReader($this->pdo))->today($now, true);
            $days[$today] = $running->energies;
            array_push($gaps, ...($running->gap ? [$today] : []));
        }

        return [$days, $gaps];
    }
}
