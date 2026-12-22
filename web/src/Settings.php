<?php

declare(strict_types=1);

namespace cSolaR;

final readonly class Settings
{
    /** @param array<mixed> $values */
    private function __construct(private array $values)
    {
    }

    public static function load(string $file): self
    {
        if (!is_file($file)) {
            throw new SettingsError('Configuration file is missing');
        }
        $values = require $file;
        if (!is_array($values)) {
            throw new SettingsError('Configuration file must return an array');
        }

        return new self($values);
    }

    public function stringOr(string $key, string $default): string
    {
        return isset($this->values[$key]) ? $this->string($key) : $default;
    }

    public function string(string $key): string
    {
        $value = $this->values[$key] ?? null;
        if (!is_string($value) || $value === '') {
            throw new SettingsError("Configuration value '$key' is missing");
        }

        return $value;
    }
}
