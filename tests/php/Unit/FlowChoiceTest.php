<?php

declare(strict_types=1);

namespace cSolaR\Tests\Unit;

use cSolaR\Domain\FlowChoice;
use cSolaR\View\FlowLayouts;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

final class FlowChoiceTest extends TestCase
{
    private const array KNOWN = ['ring', 'star'];

    public function testNothingStoredMeansTheStar(): void
    {
        self::assertEquals(new FlowChoice('star', 'star'), FlowChoice::stored(null, null, self::KNOWN));
    }

    public function testAnUnknownStoredLayoutMeansTheStar(): void
    {
        self::assertEquals(new FlowChoice('ring', 'star'), FlowChoice::stored('ring', 'gone', self::KNOWN));
    }

    public function testAFormWithKnownLayoutsIsTaken(): void
    {
        $form = ['flow_phone' => 'ring', 'flow_desktop' => 'star'];

        self::assertEquals(new FlowChoice('ring', 'star'), FlowChoice::submitted($form, self::KNOWN));
    }

    /** @param array<mixed> $form */
    #[DataProvider('refusedForms')]
    public function testAFormWithoutTwoKnownLayoutsIsRefused(array $form): void
    {
        self::assertNull(FlowChoice::submitted($form, self::KNOWN));
    }

    /** @return iterable<string, array{array<mixed>}> */
    public static function refusedForms(): iterable
    {
        yield 'empty' => [[]];
        yield 'one missing' => [['flow_phone' => 'ring']];
        yield 'unknown' => [['flow_phone' => 'ring', 'flow_desktop' => 'spiral']];
        yield 'a list' => [['flow_phone' => ['ring'], 'flow_desktop' => 'star']];
    }

    public function testLayoutsAreFoundWithNameAndInOrder(): void
    {
        $names = array_map(static fn ($layout): string => $layout->name, FlowLayouts::all());

        self::assertSame(['ring' => 'Ring', 'star' => 'Stern'], array_intersect_key($names, ['ring' => 0, 'star' => 0]));
        self::assertSame(['ring', 'star'], array_values(array_intersect(array_keys($names), self::KNOWN)));
    }
}
