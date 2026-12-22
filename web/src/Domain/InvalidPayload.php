<?php

declare(strict_types=1);

namespace cSolaR\Domain;

use RuntimeException;

/** The message is a fixed reason and never contains sent data. */
final class InvalidPayload extends RuntimeException
{
}
