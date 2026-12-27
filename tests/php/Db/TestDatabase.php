<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use PDO;

/** The database of docker-compose.yml that PHPUnit has for this checkout. */
final class TestDatabase
{
    private const SERVER = 'mysql:host=127.0.0.1;port=';
    private const USER = 'csolar';
    private const PASSWORD = 'csolar-test';
    private const DEFAULT_PORT = '33060';

    public static function checkout(): string
    {
        return dirname(__DIR__, 3);
    }

    public static function name(string $checkout): string
    {
        return 'csolar_test_' . substr(sha1($checkout), 0, 8) . '_phpunit';
    }

    /** @return array{db_dsn: string, db_user: string, db_password: string} */
    public static function settings(?string $checkout = null): array
    {
        $port = getenv('CSOLAR_DB_PORT') ?: self::DEFAULT_PORT;
        $name = self::name($checkout ?? self::checkout());

        return [
            'db_dsn' => self::SERVER . "$port;dbname=$name;charset=utf8mb4",
            'db_user' => self::USER,
            'db_password' => self::PASSWORD,
        ];
    }

    /** @param array{db_dsn: string, db_user: string, db_password: string} $settings */
    public static function create(array $settings): void
    {
        $name = (string) preg_replace('/^.*dbname=(\w+).*$/', '$1', $settings['db_dsn']);
        $server = str_replace("dbname=$name;", '', $settings['db_dsn']);
        $pdo = new PDO($server, $settings['db_user'], $settings['db_password']);
        $pdo->exec("CREATE DATABASE IF NOT EXISTS `$name`");
    }
}
