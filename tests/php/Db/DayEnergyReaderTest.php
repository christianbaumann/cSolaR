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
}
