<?php

declare(strict_types=1);

use cSolaR\Http\Portal;
use cSolaR\View\Layout;
use cSolaR\View\Page;

ini_set('display_errors', '0');
require __DIR__ . '/../src/bootstrap.php';

$token = Portal::open(__DIR__ . '/../src/config.php')->requireLogin();
Layout::send(Page::Overview, $token);
