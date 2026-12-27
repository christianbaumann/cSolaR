<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Auth\Account;
use cSolaR\Auth\Accounts;
use cSolaR\Auth\Attempts;
use cSolaR\Auth\ClientAddress;
use cSolaR\Auth\Login;
use cSolaR\Auth\LoginOutcome;
use cSolaR\Auth\Password;
use cSolaR\Auth\Username;
use DateTimeImmutable;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

final class CredentialsTest extends TestCase
{
    public function testAUsernameIsTrimmedAndLowercased(): void
    {
        self::assertSame('anna.b_2-x', Username::normalise(" Anna.B_2-X \n"));
    }

    /** @return iterable<array{mixed}> */
    public static function badNames(): iterable
    {
        return [[''], ['a b'], ["o'brien"], ['jürgen'], [str_repeat('a', 33)], [['anna']], [null]];
    }

    #[DataProvider('badNames')]
    public function testOtherNamesAreRefused(mixed $name): void
    {
        self::assertNull(Username::normalise($name));
    }

    /** @return iterable<array{string, bool}> */
    public static function passwords(): iterable
    {
        yield [str_repeat('a', 11), false];
        yield [str_repeat('a', 12), true];
        yield [str_repeat('ä', 11), false];
        yield [str_repeat('a', 72), true];
        yield [str_repeat('a', 73), false];
        yield ["sonnen\0blume-2026", false];
    }

    #[DataProvider('passwords')]
    public function testLengthIsLimited(string $password, bool $acceptable): void
    {
        self::assertSame($acceptable, Password::isAcceptable($password));
    }

    public function testAPasswordIsNotNormalised(): void
    {
        $hash = Password::hash(' Sonnenblume ');

        self::assertTrue(Password::matches(' Sonnenblume ', $hash));
        self::assertFalse(Password::matches('Sonnenblume', $hash));
    }

    public function testWhatBcryptWouldCutOffDoesNotMatch(): void
    {
        $password = str_repeat('a', 72);

        self::assertFalse(Password::matches($password . 'b', Password::hash($password)));
    }

    public function testUnknownUsersCostAsMuchAsKnownOnes(): void
    {
        $expected = password_get_info(Password::hash('sonnenblume-2026'));

        self::assertSame(['cost' => Password::COST], $expected['options']);
        self::assertSame($expected, password_get_info(Password::UNKNOWN_HASH));
    }

    /** Or the time of a refusal would tell which accounts exist. */
    public function testAnUnknownUserCostsTheSamePasswordCheckAsAKnownOne(): void
    {
        $known = $this->passwordChecks(new Account('anna', Password::hash('sonnenblume-2026')));

        self::assertCount(1, $known);
        self::assertSame($known, $this->passwordChecks(null));
    }

    /**
     * What a refused login hands to password_verify: the typed text and the cost of the hash.
     *
     * @return list<array{string, array<mixed>}>
     */
    private function passwordChecks(?Account $account): array
    {
        $accounts = self::createStub(Accounts::class);
        $accounts->method('find')->willReturn($account);
        $attempts = self::createStub(Attempts::class);
        $attempts->method('admit')->willReturn(true);
        $checks = [];
        $verify = static function (string $typed, string $hash) use (&$checks): bool {
            $checks[] = [$typed, password_get_info($hash)];

            return password_verify($typed, $hash);
        };

        $login = new Login($accounts, $attempts, $verify);
        $result = $login->attempt('anna', 'x', '192.0.2.7', new DateTimeImmutable());

        self::assertSame(LoginOutcome::Wrong, $result->outcome);

        return $checks;
    }

    /** @return iterable<array{string, string}> */
    public static function addresses(): iterable
    {
        yield ['192.0.2.7', '192.0.2.7'];
        yield ['::ffff:192.0.2.7', '192.0.2.7'];
        yield ['2001:db8:1:2:aaaa:bbbb:cccc:dddd', '2001:db8:1:2::'];
        yield ['2001:db8:1:2::1', '2001:db8:1:2::'];
        yield ['not an address', 'unknown'];
    }

    #[DataProvider('addresses')]
    public function testIpv6CountsByNetwork(string $address, string $group): void
    {
        self::assertSame($group, ClientAddress::group($address));
    }
}
