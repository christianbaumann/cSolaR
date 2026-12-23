<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\LiveSnapshot;
use PDO;

/** Each live value keeps the time of the latest snapshot that held it. */
final class LiveWriter
{
    private const int JSON = JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR;

    public static function write(PDO $pdo, LiveSnapshot $live): void
    {
        $upsert = Upsert::newerOnly($pdo, 'live', ['field', 'time', 'value']);
        foreach (self::values($live) as $field => $value) {
            $upsert->write(['field' => $field, 'time' => $live->time, 'value' => json_encode($value, self::JSON)]);
        }
    }

    /** @return iterable<string, mixed> */
    private static function values(LiveSnapshot $live): iterable
    {
        foreach ($live->house as $name => $value) {
            yield (string) $name => $value;
        }
        foreach ($live->car as $name => $value) {
            yield "car.$name" => $value;
        }
    }
}
