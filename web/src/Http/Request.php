<?php

declare(strict_types=1);

namespace cSolaR\Http;

use Closure;

final readonly class Request
{
    /** @param Closure(int): string $body reads at most that many bytes */
    public function __construct(
        public string $method,
        public string $token,
        public Closure $body,
    ) {
    }

    public static function fromGlobals(): self
    {
        $method = $_SERVER['REQUEST_METHOD'] ?? null;
        $token = $_SERVER['HTTP_X_API_TOKEN'] ?? null;

        return new self(
            is_string($method) ? $method : '',
            is_string($token) ? $token : '',
            static fn (int $limit): string => (string) file_get_contents('php://input', length: max(0, $limit)),
        );
    }
}
