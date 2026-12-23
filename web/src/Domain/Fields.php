<?php

declare(strict_types=1);

namespace cSolaR\Domain;

/** Field names of contract/ingest.schema.json, used as column names and as live keys (car.<name>). */
final class Fields
{
    public const array POWER = [
        'pv_a', 'pv_b', 'pv', 'ac', 'consumption', 'grid', 'battery', 'external',
    ];

    public const array MEASURED = [...self::POWER, 'battery_soc'];

    public const array ENERGY = [
        'pv_kwh', 'feed_in_kwh', 'consumption_kwh', 'grid_draw_kwh', 'external_kwh',
    ];

    public const array STATUS = ['inverter', 'faults'];

    public const array CAR = ['name', 'connected', 'charging', 'power', 'soc'];
}
