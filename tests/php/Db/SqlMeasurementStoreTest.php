<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Storage\DatabaseError;

require_once __DIR__ . '/StorageTestCase.php';

final class SqlMeasurementStoreTest extends StorageTestCase
{
    public function testARepeatedBucketMergesInOrder(): void
    {
        $this->store('{"buckets":[{"time":"2026-06-01T10:00:00Z","pv":1,"ac":2},'
            . '{"time":"2026-06-01T10:00:00Z","pv":3}]}');

        self::assertSame([3.0, 2.0], $this->row('SELECT pv, ac FROM buckets'));
    }

    public function testZeroFalseAndNoFaultsAreValues(): void
    {
        $this->live('10:00:00', '"pv":5,"status":{"faults":["f"]},"car":{"charging":true,"power":7}');
        $this->live('10:00:30', '"pv":0,"status":{"faults":[]},"car":{"charging":false,"power":0}');

        self::assertSame([0.0, '[]'], $this->row('SELECT pv, faults FROM live_house'));
        self::assertSame([0, 0.0], $this->row('SELECT charging, power FROM live_car'));
    }

    public function testAnOlderSnapshotIsIgnoredPerSource(): void
    {
        $this->live('10:00:30', '"car":{"soc":55}');
        $this->live('10:00:00', '"pv":100,"car":{"soc":1,"name":"old"}');

        self::assertSame([100.0], $this->row('SELECT pv FROM live_house'));
        self::assertSame(
            ['2026-06-01 10:00:30', 55.0, null],
            $this->row('SELECT time, soc, name FROM live_car'),
        );
    }

    public function testASnapshotOfTheSameTimeIsAccepted(): void
    {
        $this->live('10:00:00', '"pv":1');
        $this->live('10:00:00', '"pv":2');

        self::assertSame([2.0], $this->row('SELECT pv FROM live_house'));
    }

    public function testTheChargeLevelKeepsItsOwnTime(): void
    {
        $this->live('10:00:00', '"car":{"soc":55}');
        $this->live('10:05:00', '"car":{"connected":false}');

        self::assertSame(
            ['2026-06-01 10:05:00', '2026-06-01 10:00:00', 55.0],
            $this->row('SELECT time, soc_time, soc FROM live_car'),
        );
    }

    public function testASnapshotWithoutValuesChangesNothing(): void
    {
        $this->live('10:00:00', '"pv":1,"car":{"soc":2}');
        $this->live('10:05:00', '"car":{},"status":{},"totals":{}');

        self::assertSame(['2026-06-01 10:00:00'], $this->row('SELECT time FROM live_house'));
        self::assertSame(['2026-06-01 10:00:00'], $this->row('SELECT time FROM live_car'));
    }

    public function testAFailureStoresNothing(): void
    {
        $this->pdo->exec('DROP TABLE days');

        try {
            $this->store('{"buckets":[{"time":"2026-06-01T10:00:00Z"}],"days":[{"date":"2026-06-01"}]}');
            self::fail('expected a DatabaseError');
        } catch (DatabaseError) {
            self::assertSame([0], $this->row('SELECT COUNT(*) FROM buckets'));
        }
    }

    private function live(string $time, string $fields): void
    {
        $this->store('{"live":{"time":"2026-06-01T' . $time . 'Z",' . $fields . '}}');
    }
}
