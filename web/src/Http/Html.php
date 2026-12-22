<?php

declare(strict_types=1);

namespace cSolaR\Http;

/** The portal's unstyled German pages. Arguments must be constants or hex tokens. */
final class Html
{
    public static function page(string $body): void
    {
        header('Content-Type: text/html; charset=utf-8');
        echo '<!doctype html><html lang="de"><head><meta charset="utf-8">'
            . '<meta name="viewport" content="width=device-width, initial-scale=1">'
            . "<title>cSolaR</title></head><body><h1>cSolaR</h1>$body</body></html>";
    }

    public static function loginForm(string $token, string $message): string
    {
        return ($message === '' ? '' : "<p role=\"alert\">$message</p>")
            . '<form method="post" action="login.php">' . self::hidden($token)
            . '<p><label>Benutzername <input name="username" autocomplete="username" required></label></p>'
            . '<p><label>Passwort <input type="password" name="password" '
            . 'autocomplete="current-password" required></label></p>'
            . '<button>Anmelden</button></form>';
    }

    public static function logoutForm(string $token): string
    {
        return '<form method="post" action="logout.php">' . self::hidden($token) . '<button>Abmelden</button></form>';
    }

    private static function hidden(string $token): string
    {
        return "<input type=\"hidden\" name=\"csrf\" value=\"$token\">";
    }
}
