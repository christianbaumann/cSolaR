<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Auth\Attempts;
use DateTimeImmutable;
use PDO;

final readonly class SqlAttempts implements Attempts
{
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

    /** @param list<mixed> $values */
    private function run(string $sql, array $values): void
    {
        $this->pdo->prepare($sql)->execute($values);
    }
}
