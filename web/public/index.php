<?php

declare(strict_types=1);

use cSolaR\Http\Portal;
use cSolaR\Storage\SqlPreferences;
use cSolaR\View\FlowLayouts;
use cSolaR\View\Layout;
use cSolaR\View\Page;

ini_set('display_errors', '0');
require __DIR__ . '/../src/bootstrap.php';

$portal = Portal::open(__DIR__ . '/../src/config.php');
$member = $portal->requireLogin();
$flow = (new SqlPreferences($portal->database()))->choice($member->name, FlowLayouts::ids());
Layout::send(Page::Overview, $member->token, $flow);
