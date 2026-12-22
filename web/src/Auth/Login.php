<?php

declare(strict_types=1);

namespace cSolaR\Auth;

use DateTimeImmutable;

final readonly class Login
{
    public function __construct(private Accounts $accounts, private Attempts $attempts)
    {
    }

    public function attempt(mixed $name, mixed $password, string $client, DateTimeImmutable $now): LoginResult
    {
        $normalised = Username::normalise($name);
        $account = $normalised === null ? null : $this->accounts->find($normalised);

        return new LoginResult($this->judge($account, $password, $client, $now), $account);
    }

    private function judge(?Account $account, mixed $password, string $client, DateTimeImmutable $now): LoginOutcome
    {
        if (!$this->attempts->admit($client, $now)) {
            return LoginOutcome::Blocked;
        }
        if (!Password::matches($password, $account?->passwordHash)) {
            return LoginOutcome::Wrong;
        }
        $this->attempts->clear($client);

        return LoginOutcome::Success;
    }
}
