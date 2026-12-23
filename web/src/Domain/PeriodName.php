<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use DateTimeImmutable;

/** The periods of the energy report. */
enum PeriodName: string
{
    case Today = 'today';
    case Yesterday = 'yesterday';
    case Week = 'week';
    case Month = 'month';
    case Year = 'year';
    case LastSevenDays = 'last7';
    case Total = 'total';

    /** What one bar covers. */
    public function unit(): string
    {
        return match ($this) {
            self::Year => 'month',
            self::Total => 'year',
            default => 'day',
        };
    }

    /** Whether earlier periods of this kind can be browsed. */
    public function steps(): bool
    {
        return in_array($this, [self::Week, self::Month, self::Year], true);
    }

    /**
     * @param int $back periods before the current one
     * @return array{string, string} the first and last date
     */
    public function range(DateTimeImmutable $today, int $back, ?string $first): array
    {
        $date = static fn (DateTimeImmutable $day): string => $day->format('Y-m-d');
        $ago = static fn (int $days): string => $date($today->modify("-$days days"));

        return match ($this) {
            self::Today => [$ago(0), $ago(0)],
            self::Yesterday => [$ago(1), $ago(1)],
            self::LastSevenDays => [$ago(6), $ago(0)],
            self::Total => [$first ?? $ago(0), $ago(0)],
            default => array_map($date, $this->calendar($today, $back)),
        };
    }

    /** @return array{DateTimeImmutable, DateTimeImmutable} a whole week (from Monday), month or year */
    private function calendar(DateTimeImmutable $today, int $back): array
    {
        [$start, $length] = match ($this) {
            self::Week => [$today->modify('-' . ((int) $today->format('N') - 1) . ' days'), 'week'],
            self::Month => [$today->modify('first day of this month'), 'month'],
            default => [$today->modify('first day of january'), 'year'],
        };
        $start = $start->modify("-$back $length");

        return [$start, $start->modify("+1 $length -1 day")];
    }
}
