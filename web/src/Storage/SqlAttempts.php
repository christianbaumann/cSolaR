<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Auth\Attempts;
use DateTimeImmutable;
use PDO;
use PDOException;

final readonly class SqlAttempts implements Attempts
{
    private const int TRIES = 3;

    private const string DEADLOCK = '40001';

    public function __construct(private PDO $pdo)
    {
    }

    public function admit(string $client, DateTimeImmutable $now): bool
    {
        $this->prune($now);
        $this->run('INSERT INTO login_failures (client, time) VALUES (?, ?)', [$client, UtcTime::format($now)]);
        $own = $this->pdo->lastInsertId();
        if ($this->count($client) <= self::LIMIT) {
            return true;
        }
        $this->run('DELETE FROM login_failures WHERE id = ?', [$own]);

        return false;
    }

    public function clear(string $client): void
    {
        $this->run('DELETE FROM login_failures WHERE client = ?', [$client]);
    }

    private function prune(DateTimeImmutable $now): void
    {
        $oldest = $now->modify('-' . self::WINDOW_SECONDS . ' seconds');
        $this->run('DELETE FROM login_failures WHERE time < ?', [UtcTime::format($oldest)]);
    }

    private function count(string $client): int
    {
        $statement = $this->pdo->prepare('SELECT COUNT(*) FROM login_failures WHERE client = ?');
        $statement->execute([$client]);

        return (int) $statement->fetchColumn();
    }

    /**
     * Each statement is a transaction of its own, so one the database broke off runs again.
     *
     * @param list<mixed> $values
     */
    private function run(string $sql, array $values, int $tries = self::TRIES): void
    {
        try {
            $this->pdo->prepare($sql)->execute($values);
        } catch (PDOException $error) {
            $this->rethrowUnlessRetryable($error, $tries);
            $this->run($sql, $values, $tries - 1);
        }
    }

    private function rethrowUnlessRetryable(PDOException $error, int $tries): void
    {
        if ($tries <= 1 || ($error->errorInfo[0] ?? null) !== self::DEADLOCK) {
            throw $error;
        }
    }
}
