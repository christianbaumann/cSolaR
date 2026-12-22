<?php

declare(strict_types=1);

namespace cSolaR\Http;

use cSolaR\Auth\ClientAddress;
use cSolaR\Auth\Login;
use cSolaR\Auth\LoginOutcome;
use cSolaR\Auth\LoginResult;
use cSolaR\Storage\SqlAccounts;
use cSolaR\Storage\SqlAttempts;

final readonly class LoginPage
{
    public const string EXPIRED = 'Die Seite war abgelaufen. Bitte erneut anmelden.';

    private const string WRONG = 'Benutzername oder Passwort ist falsch.';

    private const string BLOCKED = 'Zu viele Fehlversuche. Bitte in 15 Minuten erneut versuchen.';

    public function __construct(private Portal $portal)
    {
    }

    public function show(string $message = ''): void
    {
        $this->form($this->portal->session(), $message);
    }

    /** @param array<mixed> $form */
    public function submit(array $form, string $address): void
    {
        $this->portal->refuseWithoutCookie();
        $session = $this->portal->session();
        if (!$session->accepts($form['csrf'] ?? null)) {
            $this->form($session, self::EXPIRED);

            return;
        }
        $this->answer($session, $this->attempt($form, $address), $address);
    }

    /** @param array<mixed> $form */
    private function attempt(array $form, string $address): LoginResult
    {
        $pdo = $this->portal->database();
        $login = new Login(new SqlAccounts($pdo), new SqlAttempts($pdo));
        $client = ClientAddress::group($address);

        return $login->attempt($form['username'] ?? null, $form['password'] ?? null, $client, $this->portal->now);
    }

    private function answer(PortalSession $session, LoginResult $result, string $address): void
    {
        if ($result->outcome === LoginOutcome::Success && $result->known !== null) {
            $session->logIn($result->known);
            header('Location: ./', true, 303);

            return;
        }
        $this->refuse($session, $result, $address);
    }

    private function refuse(PortalSession $session, LoginResult $result, string $address): void
    {
        $blocked = $result->outcome === LoginOutcome::Blocked;
        $name = $result->known->name ?? 'unknown';
        error_log('cSolaR login ' . ($blocked ? 'blocked' : 'failed') . ": $address user $name");
        if ($blocked) {
            http_response_code(429);
        }
        $this->form($session, $blocked ? self::BLOCKED : self::WRONG);
    }

    private function form(PortalSession $session, string $message): void
    {
        $token = $session->token();
        session_write_close();
        Html::page(Html::loginForm($token, $message));
    }
}
