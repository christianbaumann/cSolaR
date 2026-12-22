<?php

declare(strict_types=1);

namespace cSolaR\Domain\Contract;

use cSolaR\Domain\InvalidPayload;
use stdClass;

/**
 * Returns the fields that are present.
 *
 * @implements Rule<array<string, mixed>>
 */
final readonly class ObjectRule implements Rule
{
    /**
     * @param array<string, Rule<mixed>> $fields
     * @param list<string> $required
     */
    public function __construct(public array $fields, private array $required = [])
    {
    }

    public function check(mixed $value): array
    {
        $given = $this->members($value);
        $checked = [];
        foreach (array_intersect_key($this->fields, $given) as $name => $rule) {
            $checked[$name] = $rule->check($given[$name]);
        }

        return $checked;
    }

    /** @return array<mixed> */
    private function members(mixed $value): array
    {
        if (!$value instanceof stdClass) {
            throw new InvalidPayload('not an object');
        }
        $given = get_object_vars($value);
        $unknown = array_diff_key($given, $this->fields);
        if ($unknown !== [] || array_diff($this->required, array_keys($given)) !== []) {
            throw new InvalidPayload('unknown or missing field');
        }

        return $given;
    }
}
