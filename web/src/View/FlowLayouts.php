<?php

declare(strict_types=1);

namespace cSolaR\View;

use cSolaR\Domain\FlowChoice;
use UnexpectedValueException;

/** The layouts of the flow picture, found in web/src/View/flow/. */
final class FlowLayouts
{
    /** @return array<string, FlowLayout> by id, in the order of their positions */
    public static function all(): array
    {
        $layouts = [];
        foreach (glob(__DIR__ . '/flow/*.php') ?: [] as $file) {
            $layouts[basename($file, '.php')] = self::load($file);
        }
        uasort($layouts, static fn (FlowLayout $a, FlowLayout $b): int => $a->position <=> $b->position);

        return $layouts;
    }

    /** @return list<string> */
    public static function ids(): array
    {
        return array_keys(self::all());
    }

    /** One picture, or one per screen if they differ: CSS shows the one that fits. */
    public static function pictures(FlowChoice $choice): string
    {
        if ($choice->phone === $choice->desktop) {
            return self::picture($choice->phone, '');
        }

        return self::picture($choice->phone, ' data-screen="phone"')
            . self::picture($choice->desktop, ' data-screen="desktop"');
    }

    private static function picture(string $id, string $screen): string
    {
        $markup = (self::all()[$id]->markup)();

        return "<link rel=\"stylesheet\" href=\"assets/flow/$id.css\">"
            . "<div class=\"flow-picture\" data-layout=\"$id\"$screen>$markup</div>";
    }

    private static function load(string $file): FlowLayout
    {
        $layout = require $file;

        return $layout instanceof FlowLayout ? $layout : throw new UnexpectedValueException('Not a layout');
    }
}
