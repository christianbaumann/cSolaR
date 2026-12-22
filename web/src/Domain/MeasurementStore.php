<?php

declare(strict_types=1);

namespace cSolaR\Domain;

interface MeasurementStore
{
    /** Stores the whole payload or nothing. */
    public function store(Payload $payload): void;
}
