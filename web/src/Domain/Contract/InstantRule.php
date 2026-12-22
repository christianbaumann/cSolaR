<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\InvalidPayload;
use DateTimeImmutable;
use DateTimeZone;

/**
 * A UTC instant such as 2026-06-01T10:00:30Z.
 *
 * @implements Rule<DateTimeImmutable>
 */
final readonly class InstantRule implements Rule
{
    private const string TIME = 'T(?:[01]\d|2[0-3]):';

    private function __construct(private string $clock)
    {
    }

    public static function anySecond(): self
    {
        return new self('[0-5]\d:[0-5]\d');
    }

    public static function fiveMinuteStart(): self
    {
        return new self('[0-5][05]:00');
    }

    public function check(mixed $value): DateTimeImmutable
    {
        $pattern = '/\A(.{10})' . self::TIME . $this->clock . 'Z\z/';
        if (!is_string($value) || preg_match($pattern, $value, $parts) !== 1) {
            throw new InvalidPayload('not a UTC time');
        }
        (new DateRule())->check($parts[1]);

        return new DateTimeImmutable($value, new DateTimeZone('UTC'));
    }
}
