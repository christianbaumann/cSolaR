<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\Contract\ObjectRule;
use cSolaR\Domain\Contract\PayloadRules;
use cSolaR\Domain\Fields;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

/** Guards against PHP and contract/ingest.schema.json drifting apart. */
final class PayloadRulesTest extends TestCase
{
    private const string SCHEMA = __DIR__ . '/../../../contract/ingest.schema.json';

    /** @return iterable<string, array{ObjectRule, list<string>}> */
    public static function objects(): iterable
    {
        yield 'payload' => [PayloadRules::payload(), ['properties']];
        foreach (['live', 'bucket', 'day', 'car', 'status', 'totals'] as $name) {
            yield $name => [PayloadRules::$name(), ['$defs', $name, 'properties']];
        }
    }

    /** @param list<string> $path */
    #[DataProvider('objects')]
    public function testFieldsMatchTheSchema(ObjectRule $rule, array $path): void
    {
        self::assertEqualsCanonicalizing($this->properties($path), array_keys($rule->fields));
    }

    public function testColumnListsMatchTheSchema(): void
    {
        self::assertEqualsCanonicalizing($this->properties(['$defs', 'car', 'properties']), Fields::CAR);
        self::assertEqualsCanonicalizing($this->properties(['$defs', 'status', 'properties']), Fields::STATUS);
        self::assertEqualsCanonicalizing($this->properties(['$defs', 'totals', 'properties']), Fields::ENERGY);
    }

    /**
     * @param list<string> $path
     * @return list<int|string>
     */
    private function properties(array $path): array
    {
        $node = json_decode((string) file_get_contents(self::SCHEMA), true);
        foreach ($path as $key) {
            self::assertIsArray($node);
            $node = $node[$key];
        }
        self::assertIsArray($node);

        return array_keys($node);
    }
}
