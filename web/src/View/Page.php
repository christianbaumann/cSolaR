<?php

declare(strict_types=1);

namespace cSolaR\View;

/** The pages in the navigation. The value is the page's address. */
enum Page: string
{
    case Overview = './';
    case Reports = 'reports.php';
    case Settings = 'settings.php';

    public function label(): string
    {
        return match ($this) {
            self::Overview => 'Übersicht',
            self::Reports => 'Berichte',
            self::Settings => 'Einstellungen',
        };
    }

    public function icon(): string
    {
        return match ($this) {
            self::Overview => 'house',
            self::Reports => 'chart-bar',
            self::Settings => 'gear',
        };
    }

    /** @return list<string> the slots, each filled by web/src/View/widgets/<name>.php */
    public function widgets(): array
    {
        return match ($this) {
            self::Overview => ['flow', 'stats'],
            self::Reports => ['power', 'energy'],
            self::Settings => [],
        };
    }
}
