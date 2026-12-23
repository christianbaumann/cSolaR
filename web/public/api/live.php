<?php

declare(strict_types=1);

use cSolaR\Http\Portal;
use cSolaR\Http\Response;
use cSolaR\Storage\LiveReader;

ini_set('display_errors', '0');
require __DIR__ . '/../../src/bootstrap.php';

$portal = Portal::open(__DIR__ . '/../../src/config.php');
$portal->requireApiLogin();
$values = (new LiveReader($portal->database()))->read($portal->now);
Response::data(['values' => $values])->send();
