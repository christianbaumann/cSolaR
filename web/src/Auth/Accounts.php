<?php

declare(strict_types=1);

namespace cSolaR\Auth;

interface Accounts
{
    public function find(string $name): ?Account;
}
