<?php

declare(strict_types=1);

namespace cSolaR\View;

use cSolaR\Domain\FlowChoice;

/** The form of "Einstellungen". The token and the message must be a hex token and a constant. */
final class SettingsForm
{
    public static function html(string $token, FlowChoice $flow, string $message): string
    {
        $alert = $message === '' ? '' : "<p role=\"alert\">$message</p>";

        return "<form class=\"card\" method=\"post\" action=\"settings.php\"><h2>Flussbild</h2>$alert"
            . "<input type=\"hidden\" name=\"csrf\" value=\"$token\">"
            . self::select('flow_phone', 'Telefon', $flow->phone)
            . self::select('flow_desktop', 'Computer', $flow->desktop)
            . '<button>Speichern</button></form>';
    }

    private static function select(string $field, string $label, string $chosen): string
    {
        $options = '';
        foreach (FlowLayouts::all() as $id => $layout) {
            $mark = $id === $chosen ? ' selected' : '';
            $options .= "<option value=\"$id\"$mark>$layout->name</option>";
        }

        return "<p><label>$label <select name=\"$field\">$options</select></label></p>";
    }
}
