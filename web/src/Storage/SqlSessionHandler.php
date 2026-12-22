<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use DateTimeImmutable;
use PDO;
use PDOStatement;
use SessionHandlerInterface;
use SessionIdInterface;
use SessionUpdateTimestampHandlerInterface;

/** Sessions in the database, which holds only a hash of each id. */
final readonly class SqlSessionHandler implements
    SessionHandlerInterface,
    SessionIdInterface,
    SessionUpdateTimestampHandlerInterface
{
    public const int IDLE_SECONDS = 90 * 86_400;

    /** Without a login a session only carries a form's token. */
    public const int ANONYMOUS_SECONDS = 3600;

    private const string EXPIRED = 'last_used < IF(member, ?, ?)';

    public function __construct(private PDO $pdo, private DateTimeImmutable $now)
    {
    }

    public function open(string $path, string $name): bool
    {
        return true;
    }

    public function close(): bool
    {
        return true;
    }

    public function create_sid(): string
    {
        return bin2hex(random_bytes(32));
    }

    public function read(string $id): string
    {
        $data = $this->find($id)->fetchColumn();

        return is_string($data) ? $data : '';
    }

    public function validateId(string $id): bool
    {
        return $this->find($id)->fetchColumn() !== false;
    }

    public function write(string $id, string $data): bool
    {
        $this->run(
            'INSERT INTO sessions (id_hash, data, member, last_used) VALUES (?, ?, ?, ?) '
                . 'ON DUPLICATE KEY UPDATE data = VALUES(data), member = VALUES(member), '
                . 'last_used = VALUES(last_used)',
            [$this->key($id), $data, $this->isMember($data), UtcTime::format($this->now)],
        );

        return true;
    }

    public function updateTimestamp(string $id, string $data): bool
    {
        $this->run(
            'UPDATE sessions SET last_used = ? WHERE id_hash = ?',
            [UtcTime::format($this->now), $this->key($id)],
        );

        return true;
    }

    public function destroy(string $id): bool
    {
        $this->run('DELETE FROM sessions WHERE id_hash = ?', [$this->key($id)]);

        return true;
    }

    /** Expiry is fixed, whatever PHP's own lifetime setting says. */
    public function gc(int $max_lifetime): int
    {
        return $this->run('DELETE FROM sessions WHERE ' . self::EXPIRED, $this->limits())->rowCount();
    }

    private function find(string $id): PDOStatement
    {
        return $this->run(
            'SELECT data FROM sessions WHERE id_hash = ? AND NOT ' . self::EXPIRED,
            [$this->key($id), ...$this->limits()],
        );
    }

    private function key(string $id): string
    {
        return hash('sha256', $id);
    }

    /** 1 or 0: whether somebody is logged in. */
    private function isMember(string $data): string
    {
        $values = unserialize($data, ['allowed_classes' => false]);

        return is_array($values) && isset($values['user']) ? '1' : '0';
    }

    /** @return array{string, string} the oldest use still valid, with and without a login */
    private function limits(): array
    {
        return [$this->ago(self::IDLE_SECONDS), $this->ago(self::ANONYMOUS_SECONDS)];
    }

    private function ago(int $seconds): string
    {
        return UtcTime::format($this->now->modify("-$seconds seconds"));
    }

    /** @param list<string> $values */
    private function run(string $sql, array $values): PDOStatement
    {
        $statement = $this->pdo->prepare($sql);
        $statement->execute($values);

        return $statement;
    }
}
