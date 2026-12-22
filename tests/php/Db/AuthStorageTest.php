<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Storage\SqlAttempts;
use cSolaR\Storage\SqlSessionHandler;
use DateTimeImmutable;

require_once __DIR__ . '/StorageTestCase.php';

final class AuthStorageTest extends StorageTestCase
{
    private const string START = '2026-06-01T12:00:00Z';

    private const string MEMBER = 'a:1:{s:4:"user";s:4:"anna";}';

    private const string VISITOR = 'a:1:{s:4:"csrf";s:1:"x";}';

    public function testASessionLivesFor90IdleDays(): void
    {
        $this->sessions(self::START)->write('id', self::MEMBER);

        self::assertSame(self::MEMBER, $this->sessions(self::START . ' +90 days')->read('id'));
        self::assertTrue($this->sessions(self::START . ' +90 days')->validateId('id'));
        self::assertSame('', $this->sessions(self::START . ' +90 days +1 second')->read('id'));
        self::assertFalse($this->sessions(self::START . ' +90 days +1 second')->validateId('id'));
    }

    public function testUseRenewsASession(): void
    {
        $this->sessions(self::START)->write('id', self::MEMBER);
        $this->sessions(self::START . ' +89 days')->updateTimestamp('id', self::MEMBER);

        self::assertSame(self::MEMBER, $this->sessions(self::START . ' +170 days')->read('id'));
    }

    public function testASessionWithoutALoginLivesForAnHour(): void
    {
        $this->sessions(self::START)->write('id', self::VISITOR);

        self::assertTrue($this->sessions(self::START . ' +1 hour')->validateId('id'));
        self::assertFalse($this->sessions(self::START . ' +1 hour +1 second')->validateId('id'));
        self::assertSame(1, $this->sessions(self::START . ' +1 hour +1 second')->gc(0));
    }

    public function testOldSessionsArePruned(): void
    {
        $this->sessions(self::START)->write('old', self::MEMBER);
        $this->sessions(self::START . ' +91 days')->write('new', self::MEMBER);

        self::assertSame(1, $this->sessions(self::START . ' +91 days')->gc(0));
        self::assertSame([1], $this->row('SELECT COUNT(*) FROM sessions'));
    }

    public function testTheEleventhAttemptWithin15MinutesIsNotAdmitted(): void
    {
        for ($i = 0; $i < 10; $i++) {
            self::assertTrue($this->admit('a', self::START));
        }

        self::assertFalse($this->admit('a', self::START . ' +15 minutes'));
        self::assertTrue($this->admit('b', self::START));
        self::assertTrue($this->admit('a', self::START . ' +15 minutes +1 second'));
        self::assertSame([1], $this->row('SELECT COUNT(*) FROM login_failures'));
    }

    private function sessions(string $time): SqlSessionHandler
    {
        return new SqlSessionHandler($this->pdo, new DateTimeImmutable($time));
    }

    private function admit(string $client, string $time): bool
    {
        return (new SqlAttempts($this->pdo))->admit($client, new DateTimeImmutable($time));
    }
}
