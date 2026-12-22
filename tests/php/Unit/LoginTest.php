<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Auth\Account;
use cSolaR\Auth\Accounts;
use cSolaR\Auth\Attempts;
use cSolaR\Auth\Login;
use cSolaR\Auth\LoginOutcome;
use cSolaR\Auth\Password;
use DateTimeImmutable;
use PHPUnit\Framework\TestCase;

final class LoginTest extends TestCase
{
    public function testARefusedConnectionLearnsNothingAboutThePassword(): void
    {
        $accounts = $this->createMock(Accounts::class);
        $accounts->expects(self::once())->method('find')->willReturn(new Account('anna', 'hash'));
        $attempts = self::createStub(Attempts::class);
        $attempts->method('admit')->willReturn(false);

        $result = (new Login($accounts, $attempts))->attempt('anna', 'x', '192.0.2.7', new DateTimeImmutable());

        self::assertSame(LoginOutcome::Blocked, $result->outcome);
        self::assertSame('anna', $result->known?->name);
    }

    public function testTheRightPasswordClearsTheFailures(): void
    {
        $accounts = self::createStub(Accounts::class);
        $accounts->method('find')->willReturn(new Account('anna', Password::hash('sonnenblume-2026')));
        $attempts = $this->createMock(Attempts::class);
        $attempts->method('admit')->willReturn(true);
        $attempts->expects(self::once())->method('clear')->with('192.0.2.7');

        $login = new Login($accounts, $attempts);
        $result = $login->attempt(' Anna', 'sonnenblume-2026', '192.0.2.7', new DateTimeImmutable());

        self::assertSame(LoginOutcome::Success, $result->outcome);
    }
}
