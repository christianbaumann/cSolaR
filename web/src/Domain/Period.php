<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use DateTimeImmutable;

/** The dates the energy report shows, and how they are split into bars. */
final readonly class Period
{
    /** Enough for any history, and no date arithmetic leaves its range. */
    private const string BACK = '/^\d{1,4}$/D';

    /** The length of a date cut to the unit of a bar: 2026-06-01, 2026-06, 2026. */
    private const array KEY_LENGTHS = ['day' => 10, 'month' => 7, 'year' => 4];

    private function __construct(
        public PeriodName $name,
        private int $back,
        public string $from,
        public string $to,
    ) {
    }

    /** Null unless the name is known and `back` is a count of periods it can be browsed by. */
    public static function of(mixed $name, mixed $back, string $today, ?string $first): ?self
    {
        $name = is_string($name) ? PeriodName::tryFrom($name) : null;
        $back = self::count($back ?? '0');
        if ($name === null || $back === null || ($back > 0 && !$name->steps())) {
            return null;
        }
        [$from, $to] = $name->range(new DateTimeImmutable($today), $back, $first);

        return new self($name, $back, $from, $to);
    }

    /** The bar a date belongs to. */
    public function key(string $date): string
    {
        return substr($date, 0, self::KEY_LENGTHS[$this->name->unit()]);
    }

    /** @return list<string> the keys of all bars */
    public function keys(): array
    {
        $unit = $this->name->unit();
        $keys = [];
        $start = new DateTimeImmutable($unit === 'year' ? $this->key($this->from) . '-01-01' : $this->from);
        for ($day = $start; $day->format('Y-m-d') <= $this->to; $day = $day->modify("+1 $unit")) {
            $keys[] = $this->key($day->format('Y-m-d'));
        }

        return $keys;
    }

    public function hasPrevious(?string $first): bool
    {
        return $this->name->steps() && $first !== null && $first < $this->from;
    }

    public function hasNext(): bool
    {
        return $this->back > 0;
    }

    private static function count(mixed $back): ?int
    {
        return is_string($back) && preg_match(self::BACK, $back) === 1 ? (int) $back : null;
    }
}
