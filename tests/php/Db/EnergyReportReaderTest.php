<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Domain\Period;
use cSolaR\Storage\EnergyReportReader;
use DateTimeImmutable;

require_once __DIR__ . '/StorageTestCase.php';

/** It is Wednesday, 2026-06-03 00:10 in Berlin; the first record is of Monday. */
final class EnergyReportReaderTest extends StorageTestCase
{
    private const string PAYLOAD = '{"days":[{"date":"2026-06-01","pv_kwh":20,"feed_in_kwh":8,'
        . '"consumption_kwh":15,"grid_draw_kwh":3},{"date":"2026-06-03","pv_kwh":99}],'
        . '"buckets":[{"time":"2026-06-02T22:00:00Z","pv":2400}]}';

    public function testTodayComesFromItsIntervalsAndOnlyPastDaysSinceTheFirstAreMissed(): void
    {
        $this->store(self::PAYLOAD);
        $period = Period::of('week', null, '2026-06-03', '2026-06-01');
        self::assertNotNull($period);

        $now = new DateTimeImmutable('2026-06-02T22:10:00Z');
        $report = (new EnergyReportReader($this->pdo))->read($period, $now, '2026-06-01');

        self::assertSame([0, 1, 0, 0, 0, 0, 0], array_column($report['bars'], 'gaps'));
        $generated = array_column(array_column($report['bars'], 'values'), 'generated');
        self::assertSame([20.0, null, 0.2, null, null, null, null], $generated);
        self::assertSame(12.0, $report['bars'][0]['values']['self_consumed']);
    }

    public function testDaysBeforeTheFirstRecordAreNeitherCountedNorMarked(): void
    {
        $period = Period::of('month', '1', '2026-06-03', '2026-06-01');
        self::assertNotNull($period);

        $now = new DateTimeImmutable('2026-06-03T10:00:00Z');
        $report = (new EnergyReportReader($this->pdo))->read($period, $now, '2026-06-01');

        self::assertSame([0], array_values(array_unique(array_column($report['bars'], 'gaps'))));
        self::assertNull($report['sums']['generated']);
    }
}
