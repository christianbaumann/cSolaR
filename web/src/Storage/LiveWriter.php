<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\Fields;
use cSolaR\Domain\LiveSnapshot;
use PDO;

/** House and car each keep the time of their latest values. */
final class LiveWriter
{
    private const int ROW = 1;

    private const array HOUSE = ['id', 'time', ...Fields::MEASURED, ...Fields::STATUS, ...Fields::ENERGY];

    private const array CAR = ['id', 'time', ...Fields::CAR, 'soc_time'];

    public static function write(PDO $pdo, LiveSnapshot $live): void
    {
        $key = ['id' => self::ROW, 'time' => $live->time];
        if ($live->house !== []) {
            Upsert::newerOnly($pdo, 'live_house', self::HOUSE)->write($key + $live->house);
        }
        if ($live->car !== []) {
            $socTime = isset($live->car['soc']) ? $live->time : null;
            Upsert::newerOnly($pdo, 'live_car', self::CAR)->write($key + $live->car + ['soc_time' => $socTime]);
        }
    }
}
