<?php

declare(strict_types=1);

use cSolaR\Http\IngestEndpoint;
use cSolaR\Http\Request;
use cSolaR\Settings;
use cSolaR\Storage\SqlMeasurementStore;

ini_set('display_errors', '0');
require __DIR__ . '/../../src/bootstrap.php';

$endpoint = new IngestEndpoint(
    __DIR__ . '/../../src/config.php',
    new DateTimeImmutable(),
    static fn (Settings $settings): SqlMeasurementStore => new SqlMeasurementStore($settings),
);
$endpoint->handle(Request::fromGlobals())->send();
