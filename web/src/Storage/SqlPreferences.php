<?php

declare(strict_types=1);

namespace cSolaR\Storage;

use cSolaR\Domain\FlowChoice;
use PDO;

final readonly class SqlPreferences
{
    public function __construct(private PDO $pdo)
    {
    }

    /** @param list<string> $known */
    public function choice(string $user, array $known): FlowChoice
    {
        $statement = $this->pdo->prepare('SELECT flow_phone, flow_desktop FROM preferences WHERE user = ?');
        $statement->execute([$user]);
        $row = $statement->fetch(PDO::FETCH_NUM);
        [$phone, $desktop] = is_array($row) ? $row : [null, null];

        return FlowChoice::stored($phone, $desktop, $known);
    }

    public function save(string $user, FlowChoice $choice): void
    {
        Upsert::byKey($this->pdo, 'preferences', ['user', 'flow_phone', 'flow_desktop'])->write(
            ['user' => $user, 'flow_phone' => $choice->phone, 'flow_desktop' => $choice->desktop],
        );
    }
}
