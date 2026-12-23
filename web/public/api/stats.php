<?php

declare(strict_types=1);

use cSolaR\Http\Portal;
use cSolaR\Http\Response;
use cSolaR\Storage\EnergyStatsReader;

ini_set('display_errors', '0');
require __DIR__ . '/../../src/bootstrap.php';

$portal = Portal::open(__DIR__ . '/../../src/config.php');
$portal->requireApiLogin();
Response::data((new EnergyStatsReader($portal->database()))->read($portal->now))->send();
