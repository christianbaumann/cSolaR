<?php

// Copy to config.php (git-ignored) and fill in. Keep it only on the server.
return [
    'db_dsn' => 'mysql:host=localhost;dbname=csolar;charset=utf8mb4',
    'db_user' => 'csolar',
    'db_password' => '',
    // Senders pass this in the X-Api-Token header. Use a long random value.
    'api_token' => '',
    // Path the portal is served under, for its login cookie. Default '/'.
    'base_path' => '/',
];
