<?php

declare(strict_types=1);

namespace CSolar\Tests\Db;

use CSolar\Settings;
use CSolar\Storage\Database;
use PHPUnit\Framework\TestCase;

final class DatabaseTest extends TestCase
{
    public function testConnectionUsesUtc(): void
    {
        $pdo = Database::connect(Settings::load(__DIR__ . '/config.php'));

        $statement = $pdo->query('SELECT @@session.time_zone');

        self::assertNotFalse($statement);
        self::assertSame('+00:00', $statement->fetchColumn());
    }
}
