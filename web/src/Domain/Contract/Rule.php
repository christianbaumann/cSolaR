<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

/** @template-covariant T */
interface Rule
{
    /**
     * @return T
     * @throws \cSolaR\Domain\InvalidPayload
     */
    public function check(mixed $value): mixed;
}
