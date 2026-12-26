<?php

declare(strict_types=1);

namespace cSolaR\View;

/** The devices and their links, as assets/widgets/flow-nodes.js fills them. */
final class FlowMarkup
{
    // Node => name and icon.
    private const array NODES = [
        'car' => ['Auto', 'car-profile'],
        'solar' => ['Solar', 'solar-panel'],
        'house' => ['Haus', 'house'],
        'grid' => ['Netz', 'pylon'],
        'battery' => ['Batterie', 'battery'],
    ];

    public static function node(string $node): string
    {
        [$name, $icon] = self::NODES[$node];

        return "<div class=\"flow-node\" data-node=\"$node\" role=\"group\" aria-label=\"$name\">"
            . '<span class="flow-circle">' . Icon::svg($icon) . '</span><span class="flow-level"></span>'
            . '<span class="flow-power"><span class="flow-value">–</span> <span class="flow-unit"></span></span>'
            . '<span class="flow-word"></span></div>';
    }

    /**
     * The dots between the house and a node. It has to stand right before that node.
     *
     * @param 'across'|'down' $axis
     * @param 'in'|'out' $reverse the direction in which the dots run left or up
     */
    public static function link(string $node, string $axis, string $reverse): string
    {
        return "<span class=\"flow-link\" data-node=\"$node\" data-of=\"" . self::NODES[$node][0]
            . "\" data-axis=\"$axis\" data-reverse=\"$reverse\" aria-hidden=\"true\"></span>";
    }
}
