<?php

declare(strict_types=1);

namespace cSolaR\Tests\Db;

use cSolaR\Domain\FlowChoice;
use cSolaR\Storage\SqlPreferences;

require_once __DIR__ . '/StorageTestCase.php';

final class SqlPreferencesTest extends StorageTestCase
{
    private const array KNOWN = ['ring', 'star'];

    public function testAnAccountWithoutARowHasTheDefaults(): void
    {
        self::assertEquals(new FlowChoice('star', 'star'), $this->choice('anna'));
    }

    public function testASavedChoiceReplacesTheFormerOneOfThatAccountOnly(): void
    {
        $preferences = new SqlPreferences($this->pdo);
        $preferences->save('ben', new FlowChoice('ring', 'ring'));
        $preferences->save('anna', new FlowChoice('ring', 'ring'));

        $preferences->save('anna', new FlowChoice('star', 'ring'));

        self::assertEquals(new FlowChoice('star', 'ring'), $this->choice('anna'));
        self::assertEquals(new FlowChoice('ring', 'ring'), $this->choice('ben'));
    }

    private function choice(string $user): FlowChoice
    {
        return (new SqlPreferences($this->pdo))->choice($user, self::KNOWN);
    }
}
