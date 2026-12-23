<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\BerlinDay;
use cSolaR\Domain\DayEnergy;
use cSolaR\Domain\Energy;
use PHPUnit\Framework\Attributes\TestWith;
use PHPUnit\Framework\TestCase;

final class DayEnergyTest extends TestCase
{
    #[TestWith(['2026-06-01', '2026-05-31 22:00', '2026-06-01 22:00', 288])]
    #[TestWith(['2026-03-29', '2026-03-28 23:00', '2026-03-29 22:00', 276])]
    #[TestWith(['2026-10-25', '2026-10-24 22:00', '2026-10-25 23:00', 300])]
    public function testABerlinDayInUtc(string $date, string $start, string $end, int $intervals): void
    {
        $day = new BerlinDay($date);

        self::assertSame($start, $day->start->format('Y-m-d H:i'));
        self::assertSame($end, $day->end->format('Y-m-d H:i'));
        self::assertSame($intervals, $day->intervals());
    }

    #[TestWith(['2026-06-01', 288, 274])]
    #[TestWith(['2026-03-29', 276, 263])]
    #[TestWith(['2026-10-25', 300, 285])]
    public function testADayIsCompleteFrom95PercentOfItsIntervals(string $date, int $intervals, int $needed): void
    {
        $buckets = array_fill(0, $intervals, ['pv' => 1200.0]);
        $of = static fn (int $count): ?Energy => DayEnergy::of(new BerlinDay($date), [], array_slice($buckets, 0, $count))['pv_kwh'];

        self::assertEquals(new Energy($needed / 10, true), $of($needed));
        self::assertFalse($of($needed - 1)?->complete);
    }

    public function testGridCountsFeedInAndDrawSeparately(): void
    {
        $energies = $this->derive([['grid' => -2400.0], ['grid' => 1200.0]]);

        self::assertEquals(new Energy(0.2, false), $energies['feed_in_kwh']);
        self::assertEquals(new Energy(0.1, false), $energies['grid_draw_kwh']);
    }

    public function testAStoredValueWinsAndIsComplete(): void
    {
        $energies = $this->derive([['pv' => 1200.0]], ['pv_kwh' => 0.0]);

        self::assertEquals(new Energy(0.0, true), $energies['pv_kwh']);
    }

    public function testNoDataIsUnknownNotZero(): void
    {
        $energies = $this->derive([['pv' => null, 'consumption' => 0.0]]);

        self::assertNull($energies['pv_kwh']);
        self::assertEquals(new Energy(0.0, false), $energies['consumption_kwh']);
    }

    /**
     * @param list<array<mixed>> $buckets
     * @param array<mixed> $stored
     * @return array<string, ?Energy>
     */
    private function derive(array $buckets, array $stored = []): array
    {
        return DayEnergy::of(new BerlinDay('2026-06-01'), $stored, $buckets);
    }
}
