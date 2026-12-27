<?php

declare(strict_types=1);

use cSolaR\View\FlowLayout;
use cSolaR\View\FlowMarkup;

// A path per source and consumer, drawn from the source, so the dots run along it. Coordinates of the
// picture in assets/flow/direct.css: the circles have their centres at solar 44/74, grid 276/74,
// battery 44/260, car 276/260 and house 160/330. The devices are the corners of a pentagon and their
// texts stand outside of it, so no path passes behind a number. The path from battery to house is bent
// to clear the battery's texts.
$paths = [
    'solar>house' => 'M44 74L160 330',
    'solar>car' => 'M44 74L276 260',
    'solar>battery' => 'M44 74V260',
    'solar>grid' => 'M44 74H276',
    'battery>house' => 'M44 260Q120 260 160 330',
    'battery>car' => 'M44 260H276',
    'battery>grid' => 'M44 260L276 74',
    'grid>house' => 'M276 74L160 330',
    'grid>car' => 'M276 74V260',
    'grid>battery' => 'M276 74L44 260',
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
