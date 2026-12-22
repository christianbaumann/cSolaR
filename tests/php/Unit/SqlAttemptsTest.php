<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Storage\SqlAttempts;
use PDO;
use PDOException;
use PDOStatement;
use PHPUnit\Framework\TestCase;

/** Parallel logins can deadlock in the database, which then asks to try again. */
final class SqlAttemptsTest extends TestCase
{
    public function testADeadlockedStatementIsTriedAgain(): void
    {
        $statement = $this->createMock(PDOStatement::class);
        $statement->expects(self::exactly(3))->method('execute')->willReturnOnConsecutiveCalls(
            self::throwException($this->failure('40001')),
            self::throwException($this->failure('40001')),
            true,
        );

        $this->attempts($statement)->clear('192.0.2.7');
    }

    public function testALastingDeadlockFails(): void
    {
        $statement = $this->createMock(PDOStatement::class);
        $statement->expects(self::exactly(3))->method('execute')->willThrowException($this->failure('40001'));
        $this->expectException(PDOException::class);

        $this->attempts($statement)->clear('192.0.2.7');
    }

    public function testOtherFailuresAreNotRetried(): void
    {
        $statement = $this->createMock(PDOStatement::class);
        $statement->expects(self::once())->method('execute')->willThrowException($this->failure('42S02'));
        $this->expectException(PDOException::class);

        $this->attempts($statement)->clear('192.0.2.7');
    }

    private function attempts(PDOStatement $statement): SqlAttempts
    {
        $pdo = self::createStub(PDO::class);
        $pdo->method('prepare')->willReturn($statement);

        return new SqlAttempts($pdo);
    }

    private function failure(string $state): PDOException
    {
        $failure = new PDOException();
        $failure->errorInfo = [$state, 0, ''];

        return $failure;
    }
}
