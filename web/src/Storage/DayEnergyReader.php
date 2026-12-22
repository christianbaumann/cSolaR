<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\DayEnergy;
use cSolaR\Domain\Energy;
use PDO;

final readonly class DayEnergyReader
{
    public function __construct(private PDO $pdo)
    {
    }

    /** @return array<string, ?Energy> per daily energy field */
    public function read(BerlinDay $day): array
    {
        $stored = $this->rows('SELECT * FROM days WHERE date = ?', [$day->date]);
        $buckets = $this->rows(
            'SELECT pv, grid, consumption, external FROM buckets WHERE time >= ? AND time < ?',
            [$day->start->format('Y-m-d H:i:s'), $day->end->format('Y-m-d H:i:s')],
        );

        return DayEnergy::of($day, $stored[0] ?? [], $buckets);
    }

    /**
     * @param list<string> $values
     * @return list<array<mixed>>
     */
    private function rows(string $sql, array $values): array
    {
        $statement = $this->pdo->prepare($sql);
        $statement->execute($values);

        return array_values(array_filter($statement->fetchAll(), is_array(...)));
    }
}
