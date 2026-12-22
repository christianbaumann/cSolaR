<?php

declare(strict_types=1);

namespace cSolaR\Http;

use RuntimeException;

/** A request to turn down: the reply's text and a fixed reason for the log. */
final class Rejected extends RuntimeException
{
    public function __construct(public readonly int $status, public readonly string $reply, string $reason)
    {
        parent::__construct($reason);
    }
}
