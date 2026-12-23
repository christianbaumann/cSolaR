<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\Energy;
use cSolaR\Domain\Period;
use cSolaR\Domain\PeriodReport;
use PHPUnit\Framework\TestCase;

final class PeriodReportTest extends TestCase
{
    public function testEachBarAddsUpItsDaysAndCountsTheirGaps(): void
    {
        $days = ['2026-01-30' => self::day(1.0, 0.0), '2026-01-31' => self::day(2.0, 0.5)];
        $days['2026-03-01'] = self::day(4.0, 1.0);

        $report = PeriodReport::of(self::period('year'), $days, ['2026-01-30', '2026-01-31']);

        self::assertSame(['2026-01', 2], [$report['bars'][0]['key'], $report['bars'][0]['gaps']]);
        self::assertSame([3.0, 2.5, 0.5], self::values($report['bars'][0]['values']));
        self::assertSame([null, null, null], self::values($report['bars'][1]['values']));
        self::assertSame([7.0, 5.5, 1.5], self::values($report['sums']));
    }

    public function testSelfConsumptionNeedsBothAndIsNeverNegative(): void
    {
        $days = ['2026-01-01' => self::day(1.0, 3.0), '2026-01-02' => self::day(5.0, null)];
        $days['2026-01-03'] = self::day(4.0, 1.0);

        $sums = PeriodReport::of(self::period('year'), $days, [])['sums'];

        self::assertSame([10.0, 3.0, 4.0], self::values($sums));
    }

    public function testSumsAddUnroundedValuesAndRoundOnce(): void
    {
        $days = ['2026-01-01' => self::day(0.04, 0.0), '2026-02-01' => self::day(0.04, 0.0)];
        $days['2026-03-01'] = self::day(0.04, 0.0);

        $report = PeriodReport::of(self::period('year'), $days, []);

        self::assertSame(0.0, $report['bars'][0]['values']['generated']);
        self::assertSame(0.1, $report['sums']['generated']);
    }

    public function testNoDataIsUnknownNotZero(): void
    {
        $report = PeriodReport::of(self::period('week'), [], []);

        self::assertCount(7, $report['bars']);
        self::assertSame(
            array_fill_keys(['generated', 'self_consumed', 'fed_in', 'consumption', 'grid_draw'], null),
            $report['sums'],
        );
    }

    private static function period(string $name): Period
    {
        $period = Period::of($name, null, '2026-03-02', '2026-01-01');
        self::assertNotNull($period);

        return $period;
    }

    /**
     * @param array<string, ?float> $values
     * @return list<?float> generation, self-consumption, feed-in
     */
    private static function values(array $values): array
    {
        return [$values['generated'], $values['self_consumed'], $values['fed_in']];
    }

    /** @return array<string, ?Energy> */
    private static function day(float $pv, ?float $feedIn): array
    {
        return [
            'pv_kwh' => new Energy($pv, true),
            'feed_in_kwh' => $feedIn === null ? null : new Energy($feedIn, true),
            'consumption_kwh' => null,
            'grid_draw_kwh' => null,
        ];
    }
}
