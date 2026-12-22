<?php

declare(strict_types=1);

namespace CSolar\Storage;

use CSolar\Settings;
use PDO;
use PDOException;

final class Database
{
    private const int TIMEOUT_SECONDS = 5;

    private const array OPTIONS = [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
        PDO::ATTR_TIMEOUT => self::TIMEOUT_SECONDS,
    ];

    /** Opens a connection whose session time zone is UTC. */
    public static function connect(Settings $settings): PDO
    {
        $dsn = $settings->string('db_dsn');
        $user = $settings->string('db_user');
        $password = $settings->string('db_password');
        try {
            $pdo = new PDO($dsn, $user, $password, self::OPTIONS);
            $pdo->exec("SET time_zone = '+00:00'");
        } catch (PDOException $error) {
            throw new DatabaseError('Database connection failed', previous: $error);
        }

        return $pdo;
    }
}
