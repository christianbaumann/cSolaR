<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\Energy;
use cSolaR\Storage\DayEnergyReader;

require_once __DIR__ . '/StorageTestCase.php';

final class DayEnergyReaderTest extends StorageTestCase
{
    public function testReadsTheStoredValueAndTheBucketsOfTheBerlinDay(): void
    {
        $this->store('{"days":[{"date":"2026-06-01","consumption_kwh":9}],"buckets":['
            . '{"time":"2026-05-31T21:55:00Z","pv":99},{"time":"2026-05-31T22:00:00Z","pv":1200},'
            . '{"time":"2026-06-01T21:55:00Z","pv":2400},{"time":"2026-06-01T22:00:00Z","pv":99}]}');

        $energies = (new DayEnergyReader($this->pdo))->read(new BerlinDay('2026-06-01'));

        self::assertEquals(new Energy(0.3, false), $energies['pv_kwh']);
        self::assertEquals(new Energy(9.0, true), $energies['consumption_kwh']);
        self::assertNull($energies['external_kwh']);
    }

    private const string CLOCK_CHANGE = '{"days":[{"date":"2026-10-26","pv_kwh":9}],"buckets":['
        . '{"time":"2026-10-24T21:55:00Z","grid":-1200},{"time":"2026-10-24T22:00:00Z","grid":-2400},'
        . '{"time":"2026-10-25T22:55:00Z","grid":3600},{"time":"2026-10-25T23:00:00Z","pv":1200}]}';

    // 2026-10-25 has 25 hours in Berlin: from 22:00 UTC on the 24th to 23:00 UTC on the 25th.
    public function testARangeSplitsTheIntervalsIntoBerlinDays(): void
    {
        $this->store(self::CLOCK_CHANGE);
        $reader = new DayEnergyReader($this->pdo);

        $days = $reader->range('2026-10-24', '2026-10-27');

        self::assertSame(['2026-10-24', '2026-10-25', '2026-10-26', '2026-10-27'], array_keys($days));
        foreach ($days as $date => $energies) {
            self::assertEquals($reader->read(new BerlinDay($date)), $energies, $date);
        }
        self::assertEquals(new Energy(0.2, false), $days['2026-10-25']['feed_in_kwh']);
        self::assertEquals(new Energy(0.3, false), $days['2026-10-25']['grid_draw_kwh']);
        self::assertNull($days['2026-10-27']['pv_kwh']);
    }

    public function testTheFirstRecordIsTheEarlierOfDaysAndIntervals(): void
    {
        $reader = new DayEnergyReader($this->pdo);
        self::assertNull($reader->firstRecord());

        $this->store('{"days":[{"date":"2026-06-02","pv_kwh":1}]}');
        self::assertSame('2026-06-02', $reader->firstRecord());

        $this->store('{"buckets":[{"time":"2026-05-31T22:00:00Z","pv":1}]}');
        self::assertSame('2026-06-01', $reader->firstRecord());
    }
}
