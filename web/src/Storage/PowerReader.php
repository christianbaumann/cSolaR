<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\PowerRange;
use PDO;

/** The stored 5-minute averages of a range, oldest first; null means unknown. */
final readonly class PowerReader
{
    private const string SQL = 'SELECT time, pv, consumption, grid, battery, battery_soc FROM buckets'
        . ' WHERE time >= ? AND time < ? ORDER BY time';

    public function __construct(private PDO $pdo)
    {
    }

    /** @return list<array<mixed>> */
    public function read(PowerRange $range): array
    {
        $statement = $this->pdo->prepare(self::SQL);
        $statement->execute([UtcTime::format($range->start), UtcTime::format($range->end)]);

        return array_values(array_map(self::bucket(...), array_filter($statement->fetchAll(), is_array(...))));
    }

    /**
     * @param array<mixed> $row
     * @return array<mixed>
     */
    private static function bucket(array $row): array
    {
        /** @var array{time: string} $row */
        $row['time'] = str_replace(' ', 'T', $row['time']) . 'Z';

        return $row;
    }
}
