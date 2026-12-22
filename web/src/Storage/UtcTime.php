<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use DateTimeImmutable;
use DateTimeZone;

/** How an instant is written to a DATETIME column. */
final class UtcTime
{
    public static function format(DateTimeImmutable $time): string
    {
        return $time->setTimezone(new DateTimeZone('UTC'))->format('Y-m-d H:i:s');
    }
}
