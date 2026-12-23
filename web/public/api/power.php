<?php

declare(strict_types=1);

use cSolaR\Domain\PowerRange;
use cSolaR\Http\Portal;
use cSolaR\Http\Response;
use cSolaR\Storage\PowerReader;

ini_set('display_errors', '0');
require __DIR__ . '/../../src/bootstrap.php';

$portal = Portal::open(__DIR__ . '/../../src/config.php');
$portal->requireApiLogin();
$range = PowerRange::of($_GET['from'] ?? null, $_GET['to'] ?? null);
$response = $range === null
    ? Response::error(400, 'invalid range')
    : Response::data(['buckets' => (new PowerReader($portal->database()))->read($range)]);
$response->send();
