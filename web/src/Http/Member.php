<?php

declare(strict_types=1);

namespace cSolaR\Http;

/** The logged-in household member and the token of their forms. */
final readonly class Member
{
    public function __construct(public string $name, public string $token)
    {
    }
}
