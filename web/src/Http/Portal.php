<?php

declare(strict_types=1);

namespace cSolaR\Http;

use cSolaR\Auth\Account;
use cSolaR\Settings;
use cSolaR\Storage\Database;
use cSolaR\Storage\SqlAccounts;
use cSolaR\Storage\SqlSessionHandler;
use DateTimeImmutable;
use PDO;
use Throwable;

/** The guard of everything only household members may see. */
final class Portal
{
    private ?PDO $pdo = null;

    private function __construct(private readonly Settings $settings, public readonly DateTimeImmutable $now)
    {
    }

    /** Call before any output: from here on every failure ends the request without details. */
    public static function open(string $settingsFile): self
    {
        set_exception_handler(self::fail(...));
        header('Cache-Control: no-store');

        return new self(Settings::load($settingsFile), new DateTimeImmutable());
    }

    /** Sends a visitor without a login to the login page. */
    public function requireLogin(): Member
    {
        [$session, $account] = $this->member() ?? self::redirectToLogin();
        $token = $session->token();
        $session->keep();

        return new Member($account->name, $token);
    }

    public function requireApiLogin(): void
    {
        $member = $this->member();
        if ($member === null) {
            Response::error(401, 'unauthorised')->send();
            exit;
        }
        $member[0]->keep();
    }

    public function database(): PDO
    {
        return $this->pdo ??= Database::connect($this->settings);
    }

    /** A form posted from another site arrives without the cookie: start no session for it. */
    public function refuseWithoutCookie(): void
    {
        if (!isset($_COOKIE[PortalSession::COOKIE])) {
            header('Location: login.php?expired', true, 303);
            exit;
        }
    }

    public function session(): PortalSession
    {
        $handler = new SqlSessionHandler($this->database(), $this->now);

        return PortalSession::start($handler, $this->settings->stringOr('base_path', '/'));
    }

    /** @return array{PortalSession, Account}|null */
    private function member(): ?array
    {
        if (!isset($_COOKIE[PortalSession::COOKIE])) {
            return null;
        }
        $session = $this->session();
        $account = $session->account(new SqlAccounts($this->database()));
        if ($account !== null) {
            return [$session, $account];
        }
        $session->discard();

        return null;
    }

    private static function redirectToLogin(): never
    {
        header('Location: login.php', true, 302);
        exit;
    }

    private static function fail(Throwable $error): void
    {
        // Only the type: messages can carry credentials.
        error_log('cSolaR portal failed: ' . $error::class);
        http_response_code(500);
        echo 'Serverfehler.';
    }
}
