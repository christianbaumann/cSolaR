<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\DayEnergy;
use cSolaR\Domain\Energy;
use cSolaR\Domain\EnergyStats;
use cSolaR\Domain\EnergyStatsToday;
use DateTimeImmutable;
use PHPUnit\Framework\Attributes\TestWith;
use PHPUnit\Framework\TestCase;

final class EnergyStatsTest extends TestCase
{
    public function testFiguresOfAKnownDay(): void
    {
        $figures = EnergyStats::figures([self::day(21.4, 7.7, 16.7, 3.0)]);

        self::assertEqualsWithDelta([
            'generated_kwh' => 21.4,
            'fed_in_kwh' => 7.7,
            'self_consumed_kwh' => 13.7,
            'grid_draw_kwh' => 3.0,
            'consumption_kwh' => 16.7,
            'autarky' => 82.04,
            'self_consumption' => 64.02,
        ], $figures, 0.01);
    }

    public function testRatiosComeFromTheSumsNotFromTheDays(): void
    {
        $figures = EnergyStats::figures([self::day(1.0, 0.0, 1.0, 1.0), self::day(9.0, 9.0, 9.0, 0.0)]);

        self::assertEqualsWithDelta(90.0, $figures['autarky'], 0.01);
        self::assertEqualsWithDelta(10.0, $figures['self_consumption'], 0.01);
    }

    public function testARatioSumsOnlyDaysWithBothInputs(): void
    {
        $figures = EnergyStats::figures([self::day(10.0, 4.0, 8.0, 2.0), self::day(5.0, null, null, 3.0)]);

        self::assertSame(15.0, $figures['generated_kwh']);
        self::assertSame(4.0, $figures['fed_in_kwh']);
        self::assertSame(5.0, $figures['grid_draw_kwh']);
        self::assertSame(6.0, $figures['self_consumed_kwh']);
        self::assertSame(8.0, $figures['consumption_kwh']);
        self::assertSame(60.0, $figures['self_consumption']);
        self::assertSame(75.0, $figures['autarky']);
    }

    public function testRatiosAndSelfConsumptionStayInRange(): void
    {
        $figures = EnergyStats::figures([self::day(1.0, 2.0, 1.0, 3.0)]);

        self::assertSame(0.0, $figures['self_consumed_kwh']);
        self::assertSame(0.0, $figures['self_consumption']);
        self::assertSame(0.0, $figures['autarky']);
    }

    public function testAZeroDenominatorHasNoRatio(): void
    {
        $figures = EnergyStats::figures([self::day(0.0, 0.0, 0.0, 0.0)]);

        self::assertNull($figures['autarky']);
        self::assertNull($figures['self_consumption']);
        self::assertSame(0.0, $figures['generated_kwh']);
    }

    public function testUnknownIsNeverZero(): void
    {
        $figures = EnergyStats::figures([]);

        self::assertSame(array_fill_keys(array_keys($figures), null), $figures);
    }

    #[TestWith([true, true, false])]
    #[TestWith([true, false, true])]
    #[TestWith([false, true, true])]
    public function testAPastDayHasAGapIfAFigureIsMissingOrPartial(bool $known, bool $complete, bool $gap): void
    {
        $energies = array_fill_keys(['pv_kwh', 'feed_in_kwh', 'consumption_kwh'], new Energy(1.0, true));
        $energies['grid_draw_kwh'] = $known ? new Energy(1.0, $complete) : null;

        self::assertSame($gap, DayEnergy::hasGap($energies));
    }

    // 2026-06-01 00:00 in Berlin is 22:00 UTC; at 23:10 UTC, 12 intervals have ended 10 minutes ago.
    #[TestWith([12, false])]
    #[TestWith([11, true])]
    public function testTodayCountsOnlyIntervalsEndedMoreThanTenMinutesAgo(int $count, bool $gap): void
    {
        $today = EnergyStatsToday::of(new DateTimeImmutable('2026-05-31T23:10:00Z'), self::buckets($count), true);

        self::assertSame($gap, $today->gap);
    }

    public function testTodayIsDatedByTheEndOfItsNewestInterval(): void
    {
        $now = new DateTimeImmutable('2026-05-31T22:07:00Z');

        $today = EnergyStatsToday::of($now, self::buckets(2), true);

        self::assertSame('2026-05-31T22:10:00Z', $today->until);
        self::assertEqualsWithDelta(0.2, $today->energies['pv_kwh']?->kwh, 0.0001);
        self::assertFalse($today->gap);
    }

    public function testNothingEverRecordedIsNoGap(): void
    {
        $today = EnergyStatsToday::of(new DateTimeImmutable('2026-06-01T10:00:00Z'), [], false);

        self::assertFalse($today->gap);
        self::assertNull($today->until);
    }

    /** @return list<array<mixed>> the first intervals of 2026-06-01 */
    private static function buckets(int $count): array
    {
        $start = new DateTimeImmutable('2026-05-31T22:00:00Z');

        return array_map(static fn (int $index): array => [
            'time' => $start->modify('+' . 5 * $index . ' minutes')->format('Y-m-d H:i:s'),
            'pv' => 1200.0,
            'grid' => 0.0,
            'consumption' => 1200.0,
        ], range(0, $count - 1));
    }

    /** @return array<string, ?float> */
    private static function day(?float $pv, ?float $feedIn, ?float $consumption, ?float $draw): array
    {
        return ['pv_kwh' => $pv, 'feed_in_kwh' => $feedIn, 'consumption_kwh' => $consumption, 'grid_draw_kwh' => $draw];
    }
}
