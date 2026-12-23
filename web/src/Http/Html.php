<?php

declare(strict_types=1);

namespace cSolaR\Http;

use cSolaR\View\Document;
use cSolaR\View\Icon;

/** The login and logout forms. Arguments must be constants or hex tokens. */
final class Html
{
    public static function page(string $body): void
    {
        Document::send('<main class="login"><div class="login-card card"><h1>cSolaR</h1>' . "$body</div></main>");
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
        return '<form method="post" action="logout.php">' . self::hidden($token)
            . '<button class="icon-button" aria-label="Abmelden" title="Abmelden">' . Icon::svg('sign-out')
            . '</button></form>';
    }

    private static function hidden(string $token): string
    {
        return "<input type=\"hidden\" name=\"csrf\" value=\"$token\">";
    }
}
