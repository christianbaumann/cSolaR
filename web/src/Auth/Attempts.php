<?php

declare(strict_types=1);

namespace cSolaR\Auth;

use DateTimeImmutable;

interface Attempts
{
    public const int LIMIT = 10;

    public const int WINDOW_SECONDS = 900;

    /**
     * Counts this attempt as failed before the password is checked, so that parallel guesses
     * cannot pass the limit. False, and nothing counted, if the limit is reached.
     */
    public function admit(string $client, DateTimeImmutable $now): bool;

    public function clear(string $client): void;
}
