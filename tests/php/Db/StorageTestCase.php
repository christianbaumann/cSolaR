<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Domain\PayloadParser;
use cSolaR\Settings;
use cSolaR\Storage\Database;
use cSolaR\Storage\SqlMeasurementStore;
use DateTimeImmutable;
use PDO;
use PHPUnit\Framework\TestCase;

/** Starts each test with empty tables made from web/sql. */
abstract class StorageTestCase extends TestCase
{
    protected PDO $pdo;

    protected function setUp(): void
    {
        $this->pdo = Database::connect($this->settings());
        $this->pdo->exec('DROP TABLE IF EXISTS live_house, live_car, buckets, days, users, sessions, '
            . 'login_failures');
        foreach (glob(__DIR__ . '/../../../web/sql/*.sql') ?: [] as $file) {
            $this->apply((string) file_get_contents($file));
        }
    }

    private function apply(string $schema): void
    {
        foreach (array_filter(array_map(trim(...), explode(';', $schema))) as $statement) {
            $this->pdo->exec($statement);
        }
    }

    protected function store(string $json): void
    {
        $payload = (new PayloadParser(new DateTimeImmutable()))->parse($json);
        (new SqlMeasurementStore($this->settings()))->store($payload);
    }

    /** @return list<mixed> */
    protected function row(string $sql): array
    {
        $statement = $this->pdo->query($sql);
        self::assertNotFalse($statement);
        $row = $statement->fetch(PDO::FETCH_NUM);
        self::assertIsArray($row);

        return $row;
    }

    private function settings(): Settings
    {
        return Settings::load(__DIR__ . '/config.php');
    }
}
