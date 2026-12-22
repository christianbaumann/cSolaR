<?php

declare(strict_types=1);

namespace cSolaR\Auth;

final readonly class Account
{
    public function __construct(public string $name, public string $passwordHash)
    {
    }

    /** Changes with every newly set password. */
    public function fingerprint(): string
    {
        return hash('sha256', $this->passwordHash);
    }
}
