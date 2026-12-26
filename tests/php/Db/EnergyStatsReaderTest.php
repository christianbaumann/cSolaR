<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Storage\EnergyStatsReader;
use DateTimeImmutable;

require_once __DIR__ . '/StorageTestCase.php';

final class EnergyStatsReaderTest extends StorageTestCase
{
    public function testTheMonthIsTheBerlinCalendarMonthIncludingToday(): void
    {
        // May 31 is last month; 22:00 UTC on May 31 is already June in Berlin.
        $this->store('{"days":[' . self::day('2026-05-31', 100) . ',' . self::day('2026-06-01', 10) . ','
            . self::day('2026-06-02', 500) . '],"buckets":[' . self::bucket('2026-06-01T22:00:00Z') . ']}');

        $stats = $this->read('2026-06-02T12:00:00+02:00');

        self::assertEqualsWithDelta(10.1, $stats['month']['generated_kwh'], 0.0001);
        // Today comes from the intervals only, whatever a day row says.
        self::assertEqualsWithDelta(0.1, $stats['today']['generated_kwh'], 0.0001);
        self::assertSame('2026-06-01T22:05:00Z', $stats['today']['until']);
    }

    public function testAFinishedDayWithoutARowIsDerivedFromItsIntervals(): void
    {
        $this->store('{"buckets":[' . self::bucket('2026-06-01T10:00:00Z') . ']}');

        $stats = $this->read('2026-06-02T12:00:00+02:00');

        self::assertEqualsWithDelta(0.1, $stats['month']['generated_kwh'], 0.0001);
        self::assertTrue($stats['month']['gaps']);
    }

    public function testAMissingDayIsAGapButNotBeforeTheFirstRecord(): void
    {
        $this->store('{"days":[' . self::day('2026-06-03', 1) . ']}');

        self::assertFalse($this->read('2026-06-04T00:05:00+02:00')['month']['gaps']);
        self::assertTrue($this->read('2026-06-05T00:05:00+02:00')['month']['gaps']);
    }

    public function testTheTotalComesFromTheLifetimeCounters(): void
    {
        $this->store('{"days":[' . self::day('2026-06-01', 1) . '],"live":{"time":"2026-06-01T10:00:00Z",'
            . '"totals":{"pv_kwh":12000,"feed_in_kwh":4000,"consumption_kwh":10000,"grid_draw_kwh":2000}}}');

        $total = $this->read('2026-06-02T12:00:00+02:00')['total'];

        self::assertSame(12000.0, $total['generated_kwh']);
        self::assertSame(80.0, $total['autarky']);
        self::assertSame(2000.0, $total['grid_draw_kwh']);
        self::assertSame(10000.0, $total['consumption_kwh']);
    }

    public function testAnEmptyDatabaseKnowsNothing(): void
    {
        $stats = $this->read('2026-06-02T12:00:00+02:00');

        self::assertNull($stats['month']['generated_kwh']);
        self::assertNull($stats['total']['generated_kwh']);
        self::assertFalse($stats['today']['gaps']);
        self::assertFalse($stats['month']['gaps']);
    }

    /** @return array<string, array<string, mixed>> */
    private function read(string $now): array
    {
        return (new EnergyStatsReader($this->pdo))->read(new DateTimeImmutable($now));
    }

    private static function day(string $date, int $pv): string
    {
        return "{\"date\":\"$date\",\"pv_kwh\":$pv,\"feed_in_kwh\":0,\"consumption_kwh\":1,\"grid_draw_kwh\":0}";
    }

    private static function bucket(string $time): string
    {
        return "{\"time\":\"$time\",\"pv\":1200,\"grid\":0,\"consumption\":1200}";
    }
}
