<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Settings;
use cSolaR\SettingsError;
use PHPUnit\Framework\TestCase;

final class SettingsTest extends TestCase
{
    private const string EXAMPLE = __DIR__ . '/../../../web/src/config.example.php';

    public function testReadsAValue(): void
    {
        self::assertSame('csolar', Settings::load(self::EXAMPLE)->string('db_user'));
    }

    public function testAnAbsentOptionalValueHasADefault(): void
    {
        self::assertSame('/', Settings::load(__DIR__ . '/unreachable-config.php')->stringOr('base_path', '/'));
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
