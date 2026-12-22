<?php

declare(strict_types=1);

namespace cSolaR\Auth;

final class Username
{
    private const string ALLOWED = '/^[a-z0-9._-]{1,32}\z/';

    /** The stored spelling of what was typed, or null if it cannot name an account. */
    public static function normalise(mixed $typed): ?string
    {
        if (!is_string($typed)) {
            return null;
        }
        $name = strtolower(trim($typed));

        return preg_match(self::ALLOWED, $name) === 1 ? $name : null;
    }
}
