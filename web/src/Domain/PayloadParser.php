<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use cSolaR\Domain\Contract\PayloadRules;
use DateTimeImmutable;
use JsonException;

final readonly class PayloadParser
{
    /** A sender's clock may run ahead by this much. */
    public const int FUTURE_TOLERANCE_SECONDS = 300;

    private const int MAX_DEPTH = 16;

    public function __construct(private DateTimeImmutable $now)
    {
    }

    public function parse(string $json): Payload
    {
        $checked = PayloadRules::payload()->check($this->decode($json));

        return new Payload(
            $this->snapshot($checked['live'] ?? null),
            $this->rows($checked['buckets'] ?? []),
            $this->rows($checked['days'] ?? []),
        );
    }

    private function decode(string $json): mixed
    {
        try {
            return json_decode($json, false, self::MAX_DEPTH, JSON_THROW_ON_ERROR);
        } catch (JsonException) {
            throw new InvalidPayload('not readable JSON');
        }
    }

    private function snapshot(mixed $live): ?LiveSnapshot
    {
        $fields = is_array($live) ? $live : [];
        $time = $fields['time'] ?? null;
        if (!$time instanceof DateTimeImmutable) {
            return null;
        }
        if ($time->getTimestamp() > $this->now->getTimestamp() + self::FUTURE_TOLERANCE_SECONDS) {
            throw new InvalidPayload('live time in the future');
        }

        // A fast clock must not make values look newer than the moment they arrived.
        return LiveSnapshot::of(min($time, $this->now), $fields);
    }

    /** @return list<array<mixed>> */
    private function rows(mixed $rows): array
    {
        return is_array($rows) ? array_values(array_filter($rows, is_array(...))) : [];
    }
}
