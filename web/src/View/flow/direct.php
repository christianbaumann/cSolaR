<?php

declare(strict_types=1);

use cSolaR\View\FlowLayout;
use cSolaR\View\FlowMarkup;

// A path per source and consumer, drawn from the source, so the dots run along it. Coordinates of the
// picture in assets/flow/direct.css: the circles have their centres at solar 44/72, grid 276/72,
// house 160/152, battery 44/300 and car 276/300.
$paths = [
    'solar>house' => 'M44 72L160 152',
    'solar>car' => 'M44 72C84 250 184 240 276 300',
    'solar>battery' => 'M44 72V300',
    'solar>grid' => 'M44 72Q160 -30 276 72',
    'battery>house' => 'M44 300L160 152',
    'battery>car' => 'M44 300H276',
    'battery>grid' => 'M44 300C136 240 236 250 276 72',
    'grid>house' => 'M276 72L160 152',
    'grid>car' => 'M276 72V300',
    'grid>battery' => 'M276 72C236 250 136 240 44 300',
];

return new FlowLayout('Direkte Wege', 30, static function () use ($paths): string {
    $lines = $dots = '';
    foreach ($paths as $path => $course) {
        [$from, $to] = explode('>', $path);
        $lines .= "<path d=\"$course\"/>";
        $dots .= "<path class=\"direct-dots\" data-path=\"$path\" data-from=\"$from\" data-to=\"$to\" d=\"$course\"/>";
    }

    return "<svg class=\"direct-paths\" viewBox=\"0 0 320 400\" aria-hidden=\"true\"><g class=\"direct-lines\">$lines</g>$dots</svg>"
        . implode('', array_map(FlowMarkup::node(...), ['solar', 'grid', 'house', 'battery', 'car']));
});
