<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use DateTimeImmutable;
use DateTimeZone;
use PDO;

/** The latest live values, each with its time and its age in seconds. */
final readonly class LiveReader
{
    public function __construct(private PDO $pdo)
    {
    }

    /** @return array<string, array{value: mixed, time: string, age: int}> per field */
    public function read(DateTimeImmutable $now): array
    {
        $statement = $this->pdo->prepare('SELECT field, time, value FROM live');
        $statement->execute();
        $values = [];
        foreach ($statement->fetchAll(PDO::FETCH_NUM) as $row) {
            /** @var array{string, string, string} $row */
            $values[$row[0]] = self::entry($row[1], $row[2], $now);
        }

        return $values;
    }

    /** @return array{value: mixed, time: string, age: int} */
    private static function entry(string $time, string $value, DateTimeImmutable $now): array
    {
        $instant = new DateTimeImmutable($time, new DateTimeZone('UTC'));

        return [
            'value' => json_decode($value, true, flags: JSON_THROW_ON_ERROR),
            'time' => $instant->format('Y-m-d\TH:i:s\Z'),
            'age' => $now->getTimestamp() - $instant->getTimestamp(),
        ];
    }
}
