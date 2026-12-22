<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\Fields;

/** The bounds of contract/ingest.schema.json. */
final class PayloadRules
{
    private const int MAX_WATTS = 1_000_000;
    private const int MAX_KWH = 1_000_000_000;
    private const int MAX_PERCENT = 100;
    private const int MAX_NAME = 64;
    private const int MAX_FAULT = 128;
    private const int MAX_FAULTS = 32;
    /** One week of 5-minute intervals. */
    private const int MAX_BUCKETS = 2016;
    private const int MAX_DAYS = 400;

    public static function payload(): ObjectRule
    {
        return new ObjectRule([
            'live' => self::live(),
            'buckets' => new ListRule(self::bucket(), self::MAX_BUCKETS),
            'days' => new ListRule(self::day(), self::MAX_DAYS),
        ]);
    }

    public static function live(): ObjectRule
    {
        $parts = ['car' => self::car(), 'status' => self::status(), 'totals' => self::totals()];
        $fields = ['time' => InstantRule::anySecond()] + self::measured() + $parts;

        return new ObjectRule($fields, ['time']);
    }

    public static function bucket(): ObjectRule
    {
        $fields = ['time' => InstantRule::fiveMinuteStart()] + self::measured();

        return new ObjectRule($fields, ['time']);
    }

    public static function day(): ObjectRule
    {
        return new ObjectRule(['date' => new DateRule()] + self::energy(), ['date']);
    }

    public static function totals(): ObjectRule
    {
        return new ObjectRule(self::energy());
    }

    public static function car(): ObjectRule
    {
        return new ObjectRule([
            'name' => new TextRule(self::MAX_NAME),
            'connected' => new BooleanRule(),
            'charging' => new BooleanRule(),
            'power' => new NumberRule(0, self::MAX_WATTS),
            'soc' => self::percent(),
        ]);
    }

    public static function status(): ObjectRule
    {
        return new ObjectRule([
            'inverter' => new TextRule(self::MAX_NAME),
            'faults' => new ListRule(new TextRule(self::MAX_FAULT), self::MAX_FAULTS),
        ]);
    }

    /** @return array<string, NumberRule> */
    private static function measured(): array
    {
        $watts = new NumberRule(-self::MAX_WATTS, self::MAX_WATTS);

        return array_fill_keys(Fields::POWER, $watts) + ['battery_soc' => self::percent()];
    }

    /** @return array<string, NumberRule> */
    private static function energy(): array
    {
        return array_fill_keys(Fields::ENERGY, new NumberRule(0, self::MAX_KWH));
    }

    private static function percent(): NumberRule
    {
        return new NumberRule(0, self::MAX_PERCENT);
    }
}
