<?php

declare(strict_types=1);

namespace cSolaR\Http;

use cSolaR\Auth\Account;
use cSolaR\Auth\Accounts;
use cSolaR\Storage\SqlSessionHandler;

/** The PHP session behind the portal's cookie. */
final readonly class PortalSession
{
    public const string COOKIE = 'csolar_session';

    private function __construct(private string $path)
    {
    }

    public static function start(SqlSessionHandler $handler, string $path): self
    {
        session_set_save_handler($handler, true);
        session_start([
            'name' => self::COOKIE, 'use_strict_mode' => 1, 'use_cookies' => 1,
            'cookie_secure' => 1, 'cookie_httponly' => 1, 'cookie_samesite' => 'Lax',
            'cookie_path' => $path, 'cookie_lifetime' => SqlSessionHandler::IDLE_SECONDS,
            'cache_limiter' => '', 'gc_probability' => 0, 'lazy_write' => 1,
            'serialize_handler' => 'php_serialize',
        ]);

        return new self($path);
    }

    /** The logged-in account, unless it was removed or got a new password since. */
    public function account(Accounts $accounts): ?Account
    {
        $name = $_SESSION['user'] ?? null;
        $fingerprint = $_SESSION['fingerprint'] ?? null;
        if (!is_string($name) || !is_string($fingerprint)) {
            return null;
        }
        $account = $accounts->find($name);

        return $account !== null && hash_equals($account->fingerprint(), $fingerprint) ? $account : null;
    }

    public function token(): string
    {
        $token = $_SESSION['csrf'] ?? null;
        if (!is_string($token)) {
            // Every new session passes here, so abandoned ones cannot pile up.
            session_gc();
            $token = $_SESSION['csrf'] = bin2hex(random_bytes(32));
        }

        return $token;
    }

    public function accepts(mixed $sent): bool
    {
        $token = $_SESSION['csrf'] ?? null;

        return is_string($token) && is_string($sent) && hash_equals($token, $sent);
    }

    public function logIn(Account $account): void
    {
        session_regenerate_id(true);
        $_SESSION = ['user' => $account->name, 'fingerprint' => $account->fingerprint()];
        $this->token();
        session_write_close();
    }

    /** Renews the cookie and releases the session early. */
    public function keep(): void
    {
        $this->sendCookie((string) session_id(), time() + SqlSessionHandler::IDLE_SECONDS);
        session_write_close();
    }

    /** Leaves the browser's cookie alone: a new one could replace a newer login. */
    public function discard(): void
    {
        session_abort();
        header_remove('Set-Cookie');
    }

    public function logOut(): void
    {
        session_destroy();
        $this->sendCookie('', 1);
    }

    private function sendCookie(string $value, int $expires): void
    {
        setcookie(self::COOKIE, $value, [
            'expires' => $expires, 'path' => $this->path,
            'secure' => true, 'httponly' => true, 'samesite' => 'Lax',
        ]);
    }
}
