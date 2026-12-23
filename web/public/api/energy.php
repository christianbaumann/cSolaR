<?php

declare(strict_types=1);

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\Period;
use cSolaR\Http\Portal;
use cSolaR\Http\Response;
use cSolaR\Storage\DayEnergyReader;
use cSolaR\Storage\EnergyReportReader;

ini_set('display_errors', '0');
require __DIR__ . '/../../src/bootstrap.php';

$portal = Portal::open(__DIR__ . '/../../src/config.php');
$portal->requireApiLogin();
$pdo = $portal->database();
$first = (new DayEnergyReader($pdo))->firstRecord();
$period = Period::of($_GET['period'] ?? null, $_GET['back'] ?? null, BerlinDay::at($portal->now)->date, $first);
$response = $period === null
    ? Response::error(400, 'invalid period')
    : Response::data([
        'period' => $period->name->value,
        'from' => $period->from,
        'to' => $period->to,
        'unit' => $period->name->unit(),
        'previous' => $period->hasPrevious($first),
        'next' => $period->hasNext(),
        ...(new EnergyReportReader($pdo))->read($period, $portal->now, $first),
    ]);
$response->send();
