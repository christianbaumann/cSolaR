<?php

// Prints the SQL that creates an account or resets its password: run it in phpMyAdmin.
// Usage: php tools/create_user.php <name>

declare(strict_types=1);

use cSolaR\Auth\Password;
use cSolaR\Auth\Username;

require __DIR__ . '/../web/src/bootstrap.php';

function fail(string $message): never
{
    fwrite(STDERR, "$message\n");
    exit(1);
}

function typedLine(): string
{
    return rtrim((string) fgets(STDIN), "\r\n");
}

function prompt(string $label): string
{
    fwrite(STDERR, "$label: ");
    $line = typedLine();
    fwrite(STDERR, "\n");

    return $line;
}

function typeTwice(): string
{
    shell_exec('stty -echo');
    register_shutdown_function(static fn () => shell_exec('stty echo'));
    $password = prompt('Password');
    if ($password !== prompt('Repeat password')) {
        fail('The passwords differ.');
    }

    return $password;
}

function readPassword(): string
{
    $password = stream_isatty(STDIN) ? typeTwice() : typedLine();
    if (!Password::isAcceptable($password)) {
        fail(sprintf('Use %d characters or more, at most %d bytes.', Password::MIN_CHARACTERS, Password::MAX_BYTES));
    }

    return $password;
}

/** @param array<mixed> $arguments */
function readName(array $arguments): string
{
    $name = count($arguments) === 2 ? Username::normalise($arguments[1]) : null;

    return $name ?? fail('Usage: php tools/create_user.php <name>, with a-z, 0-9, ".", "_", "-", at most 32.');
}

$name = readName(is_array($argv ?? null) ? $argv : []);
// Name and hash hold no quote or backslash.
printf(
    "INSERT INTO users (name, password_hash) VALUES ('%s', '%s')\n"
        . "ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash);\n",
    $name,
    Password::hash(readPassword()),
);
