<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use DateTimeImmutable;
use DateTimeZone;

/** One local date as a UTC range; it has 23, 24 or 25 hours. */
final readonly class BerlinDay
{
    private const int INTERVAL_SECONDS = 300;

    public DateTimeImmutable $start;

    /** The first instant of the next day. */
    public DateTimeImmutable $end;

    public function __construct(public string $date)
    {
        $midnight = new DateTimeImmutable($date, new DateTimeZone('Europe/Berlin'));
        $utc = new DateTimeZone('UTC');
        $this->start = $midnight->setTimezone($utc);
        $this->end = $midnight->modify('+1 day')->setTimezone($utc);
    }

    /** The local date an instant falls on. */
    public static function at(DateTimeImmutable $instant): self
    {
        return new self($instant->setTimezone(new DateTimeZone('Europe/Berlin'))->format('Y-m-d'));
    }

    public function intervals(): int
    {
        return intdiv($this->end->getTimestamp() - $this->start->getTimestamp(), self::INTERVAL_SECONDS);
    }
}
