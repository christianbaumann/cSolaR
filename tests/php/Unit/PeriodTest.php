<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\Period;
use PHPUnit\Framework\Attributes\TestWith;
use PHPUnit\Framework\TestCase;

final class PeriodTest extends TestCase
{
    /** @param array{string, string} $range */
    // 2026-12-31 is a Thursday, 2027-01-03 a Sunday, 2028 a leap year.
    #[TestWith(['today', '0', '2026-12-31', ['2026-12-31', '2026-12-31']])]
    #[TestWith(['yesterday', '0', '2027-01-01', ['2026-12-31', '2026-12-31']])]
    #[TestWith(['week', '0', '2026-12-31', ['2026-12-28', '2027-01-03']])]
    #[TestWith(['week', '0', '2027-01-03', ['2026-12-28', '2027-01-03']])]
    #[TestWith(['week', '1', '2027-01-04', ['2026-12-28', '2027-01-03']])]
    #[TestWith(['month', '0', '2028-02-10', ['2028-02-01', '2028-02-29']])]
    #[TestWith(['month', '1', '2027-01-31', ['2026-12-01', '2026-12-31']])]
    #[TestWith(['month', '1', '2026-03-31', ['2026-02-01', '2026-02-28']])]
    #[TestWith(['year', '1', '2028-02-29', ['2027-01-01', '2027-12-31']])]
    #[TestWith(['last7', '0', '2026-03-31', ['2026-03-25', '2026-03-31']])]
    #[TestWith(['total', '0', '2027-05-01', ['2025-06-15', '2027-05-01']])]
    public function testBoundaries(string $name, string $back, string $today, array $range): void
    {
        $period = Period::of($name, $back, $today, '2025-06-15');

        self::assertSame($range, [$period?->from, $period?->to]);
    }

    public function testBarsAreDaysMonthsOrYears(): void
    {
        $keys = static fn (string $name): array => Period::of($name, null, '2027-02-10', '2025-06-15')?->keys() ?? [];

        self::assertCount(28, $keys('month'));
        self::assertSame(['2027-02-08', '2027-02-14'], [$keys('week')[0], $keys('week')[6]]);
        self::assertSame(['2027-01', '2027-12', 12], [$keys('year')[0], $keys('year')[11], count($keys('year'))]);
        self::assertSame(['2025', '2026', '2027'], $keys('total'));
        self::assertSame(['2027-02-09'], $keys('yesterday'));
    }

    /** @param array{bool, bool} $arrows previous and next */
    // Browsing stops at the period of the first record and at the current one.
    #[TestWith(['month', '0', '2026-11-30', [true, false]])]
    #[TestWith(['month', '1', '2026-11-30', [false, true]])]
    #[TestWith(['month', '0', '2026-12-01', [false, false]])]
    #[TestWith(['month', '0', null, [false, false]])]
    #[TestWith(['last7', '0', '2020-01-01', [false, false]])]
    public function testBrowsing(string $name, string $back, ?string $first, array $arrows): void
    {
        $period = Period::of($name, $back, '2026-12-23', $first);

        self::assertSame($arrows, [$period?->hasPrevious($first), $period?->hasNext()]);
    }

    #[TestWith(['decade', '0'])]
    #[TestWith([null, '0'])]
    #[TestWith([['month'], '0'])]
    #[TestWith(['month', '-1'])]
    #[TestWith(['month', '1.5'])]
    #[TestWith(['month', '100000'])]
    #[TestWith(['month', ['1']])]
    #[TestWith(['today', '1'])]
    public function testABadRequestIsNoPeriod(mixed $name, mixed $back): void
    {
        self::assertNull(Period::of($name, $back, '2026-12-23', null));
    }
}
