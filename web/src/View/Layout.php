<?php

declare(strict_types=1);

namespace cSolaR\View;

use cSolaR\Http\Html;

/** The frame of the pages for household members: header, navigation and one slot per widget. */
final class Layout
{
    public static function send(Page $page, string $token): void
    {
        $body = self::header($token) . self::navigation($page) . self::main($page);

        Document::send($body, implode(array_map(self::assets(...), $page->widgets())));
    }

    private static function assets(string $widget): string
    {
        return "<link rel=\"stylesheet\" href=\"assets/widgets/$widget.css\">"
            . "<script type=\"module\" src=\"assets/widgets/$widget.js\"></script>";
    }

    private static function header(string $token): string
    {
        return '<header><span class="brand">cSolaR</span><div id="header-status"></div>'
            . '<button type="button" id="theme-toggle" class="icon-button" aria-label="Farbschema: Auto">'
            . Icon::svg('circle-half') . Icon::svg('sun') . Icon::svg('moon') . '</button>'
            . Html::logoutForm($token) . '</header>';
    }

    private static function navigation(Page $current): string
    {
        $links = '';
        foreach (Page::cases() as $page) {
            $mark = $page === $current ? ' aria-current="page"' : '';
            $links .= "<a href=\"$page->value\"$mark>" . Icon::svg($page->icon()) . $page->label() . '</a>';
        }

        return "<nav class=\"card\" aria-label=\"Seiten\">$links</nav>";
    }

    private static function main(Page $page): string
    {
        $slots = implode(array_map(self::slot(...), $page->widgets()));
        $kind = strtolower($page->name);

        return "<main class=\"$kind\"><h1 class=\"visually-hidden\">{$page->label()}</h1>$slots</main>";
    }

    private static function slot(string $widget): string
    {
        ob_start();
        require __DIR__ . "/widgets/$widget.php";

        return "<section id=\"widget-$widget\">" . ob_get_clean() . '</section>';
    }
}
