<?php

declare(strict_types=1);

use cSolaR\Http\LoginPage;
use cSolaR\Http\Portal;

ini_set('display_errors', '0');
require __DIR__ . '/../src/bootstrap.php';

$page = new LoginPage(Portal::open(__DIR__ . '/../src/config.php'));
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    $address = $_SERVER['REMOTE_ADDR'] ?? null;
    $page->submit($_POST, is_string($address) ? $address : '');
} else {
    $page->show(isset($_GET['expired']) ? LoginPage::EXPIRED : '');
}
