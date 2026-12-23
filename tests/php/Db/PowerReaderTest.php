<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Domain\PowerRange;
use cSolaR\Storage\PowerReader;

require_once __DIR__ . '/StorageTestCase.php';

final class PowerReaderTest extends StorageTestCase
{
    private const string PAYLOAD = '{"buckets":['
        . '{"time":"2026-06-01T21:55:00Z","pv":2400},{"time":"2026-05-31T21:55:00Z","pv":99},'
        . '{"time":"2026-05-31T22:00:00Z","grid":-1500.5,"battery_soc":55},'
        . '{"time":"2026-06-01T22:00:00Z","pv":99}]}';

    public function testReadsTheIntervalsOfTheBerlinDaysInOrder(): void
    {
        $this->store(self::PAYLOAD);
        $range = PowerRange::of('2026-06-01', '2026-06-01');
        self::assertNotNull($range);

        $buckets = (new PowerReader($this->pdo))->read($range);

        $unknown = ['pv' => null, 'consumption' => null, 'grid' => null, 'battery' => null, 'battery_soc' => null];
        self::assertSame([
            array_merge(['time' => '2026-05-31T22:00:00Z'], $unknown, ['grid' => -1500.5, 'battery_soc' => 55.0]),
            array_merge(['time' => '2026-06-01T21:55:00Z'], $unknown, ['pv' => 2400.0]),
        ], $buckets);
    }
}
