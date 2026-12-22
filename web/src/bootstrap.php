<?php

declare(strict_types=1);

// Production has no Composer: the site is uploaded as plain files.
spl_autoload_register(static function (string $class): void {
    if (!str_starts_with($class, 'cSolaR\\')) {
        return;
    }
    $file = __DIR__ . '/' . str_replace('\\', '/', substr($class, strlen('cSolaR\\'))) . '.php';
    if (is_file($file)) {
        require $file;
    }
});
