<?php

declare(strict_types=1);

namespace cSolaR\View;

/** The HTML around every page. URLs are relative, so the portal works below any path. */
final class Document
{
    private const string HEAD = '<meta charset="utf-8">'
        . '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
        . '<meta name="theme-color" content="#f5f6f8" media="(prefers-color-scheme: light)">'
        . '<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">'
        . '<title>cSolaR</title>'
        . '<link rel="manifest" href="manifest.webmanifest">'
        . '<link rel="icon" href="assets/icons/app.svg" type="image/svg+xml">'
        . '<link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png">'
        . '<script src="assets/lib/theme-init.js"></script>'
        . '<link rel="stylesheet" href="assets/app.css">'
        . '<script type="module" src="assets/app.js"></script>';

    public static function send(string $body, string $assets = ''): void
    {
        header('Content-Type: text/html; charset=utf-8');
        echo '<!doctype html><html lang="de"><head>' . self::HEAD . "$assets</head><body>$body</body></html>";
    }
}
