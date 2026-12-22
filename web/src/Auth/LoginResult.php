<?php

declare(strict_types=1);

namespace cSolaR\Auth;

final readonly class LoginResult
{
    /** @param ?Account $known the account named, whether or not the login succeeded */
    public function __construct(public LoginOutcome $outcome, public ?Account $known)
    {
    }
}
