<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\PowerRange;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

final class PowerRangeTest extends TestCase
{
    #[DataProvider('ranges')]
    public function testRunsFromBerlinMidnightToMidnight(string $from, string $to, string $start, string $end): void
    {
        $range = PowerRange::of($from, $to);

        self::assertNotNull($range);
        self::assertSame([$start, $end], [$range->start->format('m-d H:i'), $range->end->format('m-d H:i')]);
    }

    /** @return iterable<string, array{string, string, string, string}> */
    public static function ranges(): iterable
    {
        yield 'one day' => ['2026-06-21', '2026-06-21', '06-20 22:00', '06-21 22:00'];
        yield 'two days' => ['2026-06-20', '2026-06-21', '06-19 22:00', '06-21 22:00'];
        yield '23 hours' => ['2026-03-29', '2026-03-29', '03-28 23:00', '03-29 22:00'];
        yield '25 hours' => ['2026-10-25', '2026-10-25', '10-24 22:00', '10-25 23:00'];
    }

    #[DataProvider('refused')]
    public function testRefuses(mixed $from, mixed $to): void
    {
        self::assertNull(PowerRange::of($from, $to));
    }

    /** @return iterable<string, array{mixed, mixed}> */
    public static function refused(): iterable
    {
        yield 'missing' => [null, '2026-06-21'];
        yield 'a list' => ['2026-06-21', ['2026-06-21']];
        yield 'another format' => ['21.06.2026', '21.06.2026'];
        yield 'a time' => ['2026-06-21 12:00', '2026-06-21'];
        yield 'a line break' => ["2026-06-21\n", '2026-06-21'];
        yield 'an impossible date' => ['2026-02-29', '2026-03-01'];
        yield 'to before from' => ['2026-06-21', '2026-06-20'];
        yield 'three days' => ['2026-06-19', '2026-06-21'];
    }
}
