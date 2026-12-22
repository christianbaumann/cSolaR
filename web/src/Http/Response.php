<?php

declare(strict_types=1);

namespace cSolaR\Http;

final readonly class Response
{
    /** @param array<string, string> $body */
    private function __construct(public int $status, public array $body)
    {
    }

    public static function ok(): self
    {
        return new self(200, ['status' => 'ok']);
    }

    public static function error(int $status, string $message): self
    {
        return new self($status, ['error' => $message]);
    }

    public function send(): void
    {
        http_response_code($this->status);
        header('Content-Type: application/json');
        if ($this->status === 405) {
            header('Allow: POST');
        }
        echo json_encode($this->body);
    }
}
