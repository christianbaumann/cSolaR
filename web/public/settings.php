<?php

declare(strict_types=1);

use cSolaR\Http\Portal;
use cSolaR\Http\SettingsPage;
use cSolaR\Storage\SqlPreferences;

ini_set('display_errors', '0');
require __DIR__ . '/../src/bootstrap.php';

$portal = Portal::open(__DIR__ . '/../src/config.php');
$member = $portal->requireLogin();
$page = new SettingsPage($member, new SqlPreferences($portal->database()));
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    $page->submit($_POST);
} else {
    $page->show();
}
