<?php

declare(strict_types=1);

namespace CSolar\Tests\Unit;

use CSolar\Settings;
use CSolar\SettingsError;
use PHPUnit\Framework\TestCase;

final class SettingsTest extends TestCase
{
    private const string EXAMPLE = __DIR__ . '/../../../web/src/config.example.php';

    public function testReadsAValue(): void
    {
        self::assertSame('csolar', Settings::load(self::EXAMPLE)->string('db_user'));
    }

    public function testMissingFileIsReported(): void
    {
        $this->expectException(SettingsError::class);

        Settings::load(__DIR__ . '/no-such-config.php');
    }

    public function testEmptyValueIsReported(): void
    {
        $this->expectException(SettingsError::class);

        Settings::load(self::EXAMPLE)->string('api_token');
    }
}
