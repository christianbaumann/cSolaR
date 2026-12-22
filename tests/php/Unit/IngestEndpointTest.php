<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\MeasurementStore;
use cSolaR\Domain\Payload;
use cSolaR\Http\IngestEndpoint;
use cSolaR\Http\Request;
use cSolaR\Http\Response;
use DateTimeImmutable;
use PHPUnit\Framework\Attributes\TestWith;
use PHPUnit\Framework\TestCase;
use RuntimeException;

final class IngestEndpointTest extends TestCase
{
    private int $reads = 0;

    private int $stored = 0;

    private bool $storeFails = false;

    private string $log = '';

    protected function setUp(): void
    {
        $this->log = (string) tempnam(sys_get_temp_dir(), 'csolar');
    }

    protected function tearDown(): void
    {
        unlink($this->log);
    }

    public function testOnlyPostIsAllowed(): void
    {
        self::assertSame(405, $this->send('{}', method: 'GET')->status);
    }

    #[TestWith([''])]
    #[TestWith(['wrong-token'])]
    public function testTheBodyIsNotReadWithoutTheToken(string $token): void
    {
        self::assertSame(401, $this->send('{}', token: $token)->status);
        self::assertSame(0, $this->reads);
    }

    public function testAnEmptyPayloadIsStored(): void
    {
        self::assertSame(['status' => 'ok'], $this->send('{}')->body);
        self::assertSame(1, $this->stored);
    }

    #[TestWith([IngestEndpoint::MAX_BODY_BYTES, 200])]
    #[TestWith([IngestEndpoint::MAX_BODY_BYTES + 1, 413])]
    public function testTheBodyIsLimited(int $bytes, int $status): void
    {
        self::assertSame($status, $this->send(str_pad('{}', $bytes))->status);
    }

    public function testAnInvalidPayloadIsLoggedWithoutItsContent(): void
    {
        self::assertSame(400, $this->send('{"secret":1}')->status);
        $log = (string) file_get_contents($this->log);
        self::assertStringContainsString('400 unknown or missing field', $log);
        self::assertStringNotContainsString('secret', $log);
        self::assertStringNotContainsString('unit-token', $log);
    }

    public function testAStoreFailureGivesAGenericReply(): void
    {
        $this->storeFails = true;

        self::assertSame(['error' => 'server error'], $this->send('{}')->body);
    }

    #[TestWith(['no-such-config.php'])]
    #[TestWith(['unreachable-config.php'])]
    public function testWithoutAConfiguredTokenNothingIsAccepted(string $config): void
    {
        self::assertSame(500, $this->send('{}', token: '', config: $config)->status);
        self::assertSame(0, $this->stored);
    }

    private function send(
        string $body,
        string $method = 'POST',
        string $token = 'unit-token',
        string $config = 'ingest-config.php',
    ): Response {
        $read = function (int $limit) use ($body): string {
            $this->reads++;

            return substr($body, 0, $limit);
        };
        $endpoint = new IngestEndpoint(__DIR__ . "/$config", new DateTimeImmutable(), fn () => $this->store());

        // Set here: PHPUnit redirects the log after setUp.
        ini_set('error_log', $this->log);

        return $endpoint->handle(new Request($method, $token, $read));
    }

    private function store(): MeasurementStore
    {
        $store = $this->createStub(MeasurementStore::class);
        $store->method('store')->willReturnCallback(function (Payload $payload): void {
            if ($this->storeFails) {
                throw new RuntimeException('secret detail');
            }
            $this->stored++;
        });

        return $store;
    }
}
