<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Auth\Account;
use cSolaR\Auth\Accounts;
use PDO;

final readonly class SqlAccounts implements Accounts
{
    public function __construct(private PDO $pdo)
    {
    }

    public function find(string $name): ?Account
    {
        $statement = $this->pdo->prepare('SELECT name, password_hash FROM users WHERE name = ?');
        $statement->execute([$name]);
        $row = $statement->fetch(PDO::FETCH_NUM);
        if (!is_array($row) || !is_string($row[0]) || !is_string($row[1])) {
            return null;
        }

        return new Account($row[0], $row[1]);
    }
}
