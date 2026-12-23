<?php

declare(strict_types=1);

namespace cSolaR\View;

/** An icon of assets/icons, inline so that it takes the text colour. */
final class Icon
{
    public static function svg(string $name): string
    {
        // Pages lie in the public folder, whatever the host calls it.
        // The first included file is the page itself.
        $public = dirname(get_included_files()[0]);
        $svg = (string) file_get_contents("$public/assets/icons/$name.svg");

        return str_replace('<svg ', "<svg class=\"icon icon-$name\" aria-hidden=\"true\" ", trim($svg));
    }
}
