<?php

declare(strict_types=1);

namespace cSolaR\View;

/** The pages in the navigation. The value is the page's address. */
enum Page: string
{
    case Overview = './';
    case Reports = 'reports.php';

    public function label(): string
    {
        return $this === self::Overview ? 'Übersicht' : 'Berichte';
    }

    public function icon(): string
    {
        return $this === self::Overview ? 'house' : 'chart-bar';
    }

    /** @return list<string> the slots, each filled by web/src/View/widgets/<name>.php */
    public function widgets(): array
    {
        return $this === self::Overview ? ['flow', 'stats'] : ['power', 'energy'];
    }
}
