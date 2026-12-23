<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\InvalidPayload;
use cSolaR\Domain\PayloadParser;
use DateTimeImmutable;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

final class PayloadParserTest extends TestCase
{
    private const string CONTRACT = __DIR__ . '/../../../contract';

    private const string NOW = '2026-12-01T12:00:00Z';

    /** @return iterable<string, array{string}> */
    public static function examples(): iterable
    {
        return self::files('examples');
    }

    /** @return iterable<string, array{string}> */
    public static function invalid(): iterable
    {
        yield from self::files('invalid');
        // Cases the schema cannot express.
        yield 'impossible date' => ['{"days":[{"date":"2027-02-29"}]}'];
        yield 'impossible instant' => ['{"buckets":[{"time":"2027-02-29T10:00:00Z"}]}'];
        yield 'newline after a time' => ['{"live":{"time":"2026-06-01T10:00:00Z\n"}}'];
        yield 'newline after a date' => ['{"days":[{"date":"2026-06-01\n"}]}'];
        yield 'deep nesting' => [str_repeat('[', 17) . str_repeat(']', 17)];
        yield 'not JSON' => ['{"live":'];
        yield 'empty body' => [''];
        yield 'null' => ['null'];
    }

    #[DataProvider('examples')]
    public function testAcceptsTheExample(string $json): void
    {
        $this->expectNotToPerformAssertions();

        $this->parse($json);
    }

    #[DataProvider('invalid')]
    public function testRejects(string $json): void
    {
        $this->expectException(InvalidPayload::class);

        $this->parse($json);
    }

    public function testAcceptsALiveTimeAtTheFutureTolerance(): void
    {
        self::assertNotNull($this->parse('{"live":{"time":"2026-12-01T12:05:00Z"}}')->live);
    }

    public function testALiveTimeAheadIsTakenAsNow(): void
    {
        $live = $this->parse('{"live":{"time":"2026-12-01T12:05:00Z"}}')->live;

        self::assertEquals(new DateTimeImmutable(self::NOW), $live?->time);
    }

    public function testRejectsALiveTimeBeyondTheFutureTolerance(): void
    {
        $this->expectException(InvalidPayload::class);

        $this->parse('{"live":{"time":"2026-12-01T12:05:01Z"}}');
    }

    public function testCountsCharactersNotBytes(): void
    {
        $name = str_repeat('ü', 64);

        $payload = $this->parse('{"live":{"time":"2026-06-01T10:00:00Z","car":{"name":"' . $name . '"}}}');

        self::assertSame($name, $payload->live?->car['name']);
    }

    public function testEmptyStatusAndTotalsAreNoHouseValues(): void
    {
        $payload = $this->parse('{"live":{"time":"2026-06-01T10:00:00Z","status":{},"totals":{}}}');

        self::assertSame([], $payload->live?->house);
    }

    private function parse(string $json): \cSolaR\Domain\Payload
    {
        return (new PayloadParser(new DateTimeImmutable(self::NOW)))->parse($json);
    }

    /** @return iterable<string, array{string}> */
    private static function files(string $folder): iterable
    {
        foreach (glob(self::CONTRACT . "/$folder/*.json") ?: [] as $file) {
            yield basename($file) => [(string) file_get_contents($file)];
        }
    }
}
