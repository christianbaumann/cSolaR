<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use DateTimeImmutable;
use PDO;
use PDOStatement;

/** A prepared insert that overwrites only the values present. Names must be constants. */
final readonly class Upsert
{
    /** @param list<string> $columns */
    private function __construct(private PDOStatement $statement, private array $columns)
    {
    }

    /** @param list<string> $columns the key first */
    public static function byKey(PDO $pdo, string $table, array $columns): self
    {
        $updates = array_map(
            static fn (string $column): string => "$column = COALESCE(VALUES($column), $column)",
            array_slice($columns, 1),
        );

        return self::prepare($pdo, $table, $columns, $updates);
    }

    /**
     * Like byKey, but a row older than the stored one changes nothing.
     *
     * @param list<string> $columns id and time first
     */
    public static function newerOnly(PDO $pdo, string $table, array $columns): self
    {
        $updates = array_map(
            static fn (string $column): string
                => "$column = IF(VALUES(time) >= time, COALESCE(VALUES($column), $column), $column)",
            array_slice($columns, 2),
        );
        // MariaDB assigns left to right: the comparisons above need the old time.
        $updates[] = 'time = GREATEST(time, VALUES(time))';

        return self::prepare($pdo, $table, $columns, $updates);
    }

    /** @param array<mixed> $row */
    public function write(array $row): void
    {
        $this->statement->execute(array_map(
            fn (string $column): mixed => $this->value($row[$column] ?? null),
            $this->columns,
        ));
    }

    /**
     * @param list<string> $columns
     * @param list<string> $updates
     */
    private static function prepare(PDO $pdo, string $table, array $columns, array $updates): self
    {
        $sql = sprintf(
            'INSERT INTO %s (%s) VALUES (%s) ON DUPLICATE KEY UPDATE %s',
            $table,
            implode(', ', $columns),
            implode(', ', array_fill(0, count($columns), '?')),
            implode(', ', $updates),
        );

        return new self($pdo->prepare($sql), $columns);
    }

    private function value(mixed $value): mixed
    {
        return match (true) {
            is_bool($value) => (int) $value,
            is_array($value) => json_encode($value, JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR),
            $value instanceof DateTimeImmutable => $value->format('Y-m-d H:i:s'),
            default => $value,
        };
    }
}
