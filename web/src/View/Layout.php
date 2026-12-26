<?php

declare(strict_types=1);

namespace cSolaR\View;

use cSolaR\Domain\FlowChoice;
use cSolaR\Http\Html;

/** The frame of the pages for household members: header, navigation and one slot per widget. */
final class Layout
{
    /**
     * @param FlowChoice|null $flow needed by the flow widget
     * @param string $content of a page without widgets
     */
    public static function send(Page $page, string $token, ?FlowChoice $flow = null, string $content = ''): void
    {
        $body = self::header($token) . self::navigation($page) . self::main($page, self::slots($page, $flow) . $content);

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

    private static function main(Page $page, string $content): string
    {
        $kind = strtolower($page->name);

        return "<main class=\"$kind\"><h1 class=\"visually-hidden\">{$page->label()}</h1>$content</main>";
    }

    private static function slots(Page $page, ?FlowChoice $flow): string
    {
        $slot = static fn (string $widget): string => self::slot($widget, $flow);

        return implode(array_map($slot, $page->widgets()));
    }

    private static function slot(string $widget, ?FlowChoice $flow): string
    {
        ob_start();
        require __DIR__ . "/widgets/$widget.php";

        return "<section id=\"widget-$widget\">" . ob_get_clean() . '</section>';
    }
}
