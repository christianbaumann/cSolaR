<?php

declare(strict_types=1);

namespace cSolaR\Domain;

/** The ids of the flow layouts an account shows on a phone and on a computer. */
final readonly class FlowChoice
{
    public const string DEFAULT_LAYOUT = 'star';

    public function __construct(public string $phone, public string $desktop)
    {
    }

    /** @param list<string> $known a stored layout may be gone since */
    public static function stored(mixed $phone, mixed $desktop, array $known): self
    {
        $resolve = static fn (mixed $id): string => in_array($id, $known, true) ? $id : self::DEFAULT_LAYOUT;

        return new self($resolve($phone), $resolve($desktop));
    }

    /**
     * @param array<mixed> $form
     * @param list<string> $known
     */
    public static function submitted(array $form, array $known): ?self
    {
        $phone = $form['flow_phone'] ?? null;
        $desktop = $form['flow_desktop'] ?? null;
        $valid = in_array($phone, $known, true) && in_array($desktop, $known, true);

        return $valid ? new self($phone, $desktop) : null;
    }
}
