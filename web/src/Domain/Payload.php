<?php

declare(strict_types=1);

namespace cSolaR\Domain;

final readonly class Payload
{
    /**
     * @param list<array<mixed>> $buckets
     * @param list<array<mixed>> $days
     */
    public function __construct(
        public ?LiveSnapshot $live,
        public array $buckets,
        public array $days,
    ) {
    }
}
