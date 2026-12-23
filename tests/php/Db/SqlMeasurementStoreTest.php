<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Domain\Fields;
use cSolaR\Storage\DatabaseError;
use PHPUnit\Framework\Attributes\DataProvider;

require_once __DIR__ . '/StorageTestCase.php';

final class SqlMeasurementStoreTest extends StorageTestCase
{
    public function testARepeatedBucketMergesInOrder(): void
    {
        $this->store('{"buckets":[{"time":"2026-06-01T10:00:00Z","pv":1,"ac":2},'
            . '{"time":"2026-06-01T10:00:00Z","pv":3}]}');

        self::assertSame([3.0, 2.0], $this->row('SELECT pv, ac FROM buckets'));
    }

    /** @return iterable<string, array{string, string, string}> stored field, sent members, stored JSON */
    public static function liveFields(): iterable
    {
        yield from self::fields(null, array_fill_keys(Fields::MEASURED, 1.5));
        yield from self::fields('totals', array_fill_keys(Fields::ENERGY, 1.5));
        yield from self::fields('status', ['inverter' => 'ok', 'faults' => ['f']]);
        $car = ['name' => 'e-Golf', 'connected' => false, 'charging' => false, 'power' => 0, 'soc' => 55];
        yield from self::fields('car', $car);
    }

    #[DataProvider('liveFields')]
    public function testAValueKeepsItsTimeWhileItIsAbsent(string $field, string $sent, string $stored): void
    {
        $this->live('10:00:00', $sent);
        self::assertSame([$stored, '2026-06-01 10:00:00'], $this->stored($field));

        $this->live('10:05:00', $field === 'pv' ? '"grid":2' : '"pv":2');

        self::assertSame([$stored, '2026-06-01 10:00:00'], $this->stored($field));
    }

    public function testZeroFalseAndNoFaultsAreValues(): void
    {
        $this->live('10:00:00', '"pv":5,"status":{"faults":["f"]},"car":{"charging":true}');
        $this->live('10:00:30', '"pv":0,"status":{"faults":[]},"car":{"charging":false}');

        self::assertSame('0', $this->stored('pv')[0]);
        self::assertSame('[]', $this->stored('faults')[0]);
        self::assertSame('false', $this->stored('car.charging')[0]);
    }

    public function testAnOlderSnapshotOnlyFillsWhatIsNotNewer(): void
    {
        $this->live('10:00:30', '"car":{"soc":55}');
        $this->live('10:00:00', '"car":{"soc":1,"name":"old"}');

        self::assertSame(['55', '2026-06-01 10:00:30'], $this->stored('car.soc'));
        self::assertSame(['"old"', '2026-06-01 10:00:00'], $this->stored('car.name'));
    }

    public function testASnapshotOfTheSameTimeIsAccepted(): void
    {
        $this->live('10:00:00', '"pv":1');
        $this->live('10:00:00', '"pv":2');

        self::assertSame('2', $this->stored('pv')[0]);
    }

    public function testASnapshotWithoutValuesStoresNothing(): void
    {
        $this->live('10:00:00', '"car":{},"status":{},"totals":{}');

        self::assertSame([0], $this->row('SELECT COUNT(*) FROM live'));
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

    /**
     * @param array<string, mixed> $values
     * @return iterable<string, array{string, string, string}>
     */
    private static function fields(?string $part, array $values): iterable
    {
        foreach ($values as $name => $value) {
            $field = $part === 'car' ? "car.$name" : $name;
            $member = $part === null ? [$name => $value] : [$part => [$name => $value]];
            $sent = substr(json_encode($member, JSON_THROW_ON_ERROR), 1, -1);
            yield $field => [$field, $sent, json_encode($value, JSON_THROW_ON_ERROR)];
        }
    }

    /** @return list<mixed> value and time */
    private function stored(string $field): array
    {
        return $this->row("SELECT value, time FROM live WHERE field = '$field'");
    }

    private function live(string $time, string $fields): void
    {
        $this->store('{"live":{"time":"2026-06-01T' . $time . 'Z",' . $fields . '}}');
    }
}
