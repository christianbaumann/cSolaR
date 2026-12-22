<?php

declare(strict_types=1);

use cSolaR\Http\Html;
use cSolaR\Http\Portal;

ini_set('display_errors', '0');
require __DIR__ . '/../src/bootstrap.php';

$token = Portal::open(__DIR__ . '/../src/config.php')->requireLogin();
Html::page(Html::logoutForm($token));
