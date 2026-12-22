<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\Fields;
use cSolaR\Domain\MeasurementStore;
use cSolaR\Domain\Payload;
use cSolaR\Settings;
use PDO;
use PDOException;

final readonly class SqlMeasurementStore implements MeasurementStore
{
    public function __construct(private Settings $settings)
    {
    }

    public function store(Payload $payload): void
    {
        $pdo = Database::connect($this->settings);
        try {
            $pdo->beginTransaction();
            $this->write($pdo, $payload);
            $pdo->commit();
        } catch (PDOException $error) {
            // Closing the connection rolls the transaction back.
            throw new DatabaseError('Storing failed', previous: $error);
        }
    }

    private function write(PDO $pdo, Payload $payload): void
    {
        if ($payload->live !== null) {
            LiveWriter::write($pdo, $payload->live);
        }
        $buckets = Upsert::byKey($pdo, 'buckets', ['time', ...Fields::MEASURED]);
        array_map($buckets->write(...), $payload->buckets);
        $days = Upsert::byKey($pdo, 'days', ['date', ...Fields::ENERGY]);
        array_map($days->write(...), $payload->days);
    }
}
