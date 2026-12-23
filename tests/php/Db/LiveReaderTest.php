<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Storage\LiveReader;
use DateTimeImmutable;

require_once __DIR__ . '/StorageTestCase.php';

final class LiveReaderTest extends StorageTestCase
{
    public function testEveryValueComesWithItsTimeAndAge(): void
    {
        $this->store('{"live":{"time":"2026-06-01T10:00:00Z","pv":900,"status":{"faults":[]}}}');
        $this->store('{"live":{"time":"2026-06-01T10:01:00Z","car":{"charging":false}}}');

        $read = (new LiveReader($this->pdo))->read(new DateTimeImmutable('2026-06-01T12:03:00+02:00'));

        self::assertEquals([
            'pv' => ['value' => 900, 'time' => '2026-06-01T10:00:00Z', 'age' => 180],
            'faults' => ['value' => [], 'time' => '2026-06-01T10:00:00Z', 'age' => 180],
            'car.charging' => ['value' => false, 'time' => '2026-06-01T10:01:00Z', 'age' => 120],
        ], $read);
    }

    public function testNothingStoredIsNothing(): void
    {
        self::assertSame([], (new LiveReader($this->pdo))->read(new DateTimeImmutable()));
    }
}
