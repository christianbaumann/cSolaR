<?php

declare(strict_types=1);

namespace cSolaR\Auth;

use Closure;

/** Passwords are taken as typed, never trimmed or normalised. */
final class Password
{
    public const int MIN_CHARACTERS = 12;

    /** bcrypt ignores everything after this. */
    public const int MAX_BYTES = 72;

    public const int COST = 12;

    /** Of a discarded random text: an unknown user takes as long as a known one. */
    public const string UNKNOWN_HASH = '$2y$12$716CsN3yxOM3ahXs8/t3ZubM637Dl6OlUZ/WmtuUdXVz3SICQIH06';

    public static function isAcceptable(string $password): bool
    {
        return self::isUsable($password) && preg_match_all('/./su', $password) >= self::MIN_CHARACTERS;
    }

    public static function hash(string $password): string
    {
        return password_hash($password, PASSWORD_BCRYPT, ['cost' => self::COST]);
    }

    public static function matches(mixed $typed, ?string $hash, ?Closure $verify = null): bool
    {
        $usable = is_string($typed) && self::isUsable($typed);
        $verify ??= password_verify(...);
        $verified = $verify($usable ? $typed : '', $hash ?? self::UNKNOWN_HASH);

        return $usable && $hash !== null && $verified;
    }

    private static function isUsable(string $password): bool
    {
        return strlen($password) <= self::MAX_BYTES && !str_contains($password, "\0");
    }
}
