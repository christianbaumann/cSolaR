<?php

declare(strict_types=1);

namespace cSolaR\Http;

use cSolaR\Domain\FlowChoice;
use cSolaR\Storage\SqlPreferences;
use cSolaR\View\FlowLayouts;
use cSolaR\View\Layout;
use cSolaR\View\Page;
use cSolaR\View\SettingsForm;

final readonly class SettingsPage
{
    private const string REFUSED = 'Nicht gespeichert. Bitte erneut versuchen.';

    public function __construct(private Member $member, private SqlPreferences $preferences)
    {
    }

    public function show(string $message = ''): void
    {
        $flow = $this->preferences->choice($this->member->name, FlowLayouts::ids());
        $form = SettingsForm::html($this->member->token, $flow, $message);
        Layout::send(Page::Settings, $this->member->token, content: $form);
    }

    /** @param array<mixed> $form */
    public function submit(array $form): void
    {
        $choice = FlowChoice::submitted($form, FlowLayouts::ids());
        $sent = $form['csrf'] ?? null;
        if ($choice === null || !is_string($sent) || !hash_equals($this->member->token, $sent)) {
            http_response_code(400);
            $this->show(self::REFUSED);

            return;
        }
        $this->preferences->save($this->member->name, $choice);
        header('Location: settings.php', true, 303);
    }
}
