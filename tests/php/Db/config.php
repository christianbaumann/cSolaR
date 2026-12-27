<?php

// The throwaway database of docker-compose.yml, one per checkout; created when missing.

require_once __DIR__ . '/TestDatabase.php';

$settings = cSolaR\Tests\Db\TestDatabase::settings();
cSolaR\Tests\Db\TestDatabase::create($settings);

return $settings;
