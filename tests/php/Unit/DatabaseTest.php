<?php

declare(strict_types=1);

namespace CSolar\Tests\Unit;

use CSolar\Settings;
use CSolar\Storage\Database;
use CSolar\Storage\DatabaseError;
use PHPUnit\Framework\TestCase;

final class DatabaseTest extends TestCase
{
    public function testFailedConnectionHidesDetails(): void
    {
        $this->expectException(DatabaseError::class);
        $this->expectExceptionMessage('Database connection failed');

        Database::connect(Settings::load(__DIR__ . '/unreachable-config.php'));
    }
}
