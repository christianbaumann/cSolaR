<?php

declare(strict_types=1);

use cSolaR\Http\Portal;

ini_set('display_errors', '0');
require __DIR__ . '/../src/bootstrap.php';

$portal = Portal::open(__DIR__ . '/../src/config.php');
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Location: ./', true, 302);
    exit;
}
$portal->refuseWithoutCookie();
$session = $portal->session();
if ($session->accepts($_POST['csrf'] ?? null)) {
    $session->logOut();
    header('Location: login.php', true, 303);
} else {
    $session->discard();
    header('Location: login.php?expired', true, 303);
}
