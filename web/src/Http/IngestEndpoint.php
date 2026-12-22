<?php

declare(strict_types=1);

namespace cSolaR\Http;

use Closure;
use cSolaR\Domain\InvalidPayload;
use cSolaR\Domain\MeasurementStore;
use cSolaR\Domain\Payload;
use cSolaR\Domain\PayloadParser;
use cSolaR\Settings;
use DateTimeImmutable;
use Throwable;

final readonly class IngestEndpoint
{
    public const int MAX_BODY_BYTES = 1_048_576;

    /** @param Closure(Settings): MeasurementStore $store */
    public function __construct(
        private string $settingsFile,
        private DateTimeImmutable $now,
        private Closure $store,
    ) {
    }

    public function handle(Request $request): Response
    {
        try {
            $this->accept($request);

            return Response::ok();
        } catch (Rejected $rejected) {
            return $this->refuse($rejected->status, $rejected->reply, $rejected->getMessage());
        } catch (Throwable $error) {
            // Only the type: messages can carry sent data or credentials.
            return $this->refuse(500, 'server error', $error::class);
        }
    }

    private function accept(Request $request): void
    {
        if ($request->method !== 'POST') {
            throw new Rejected(405, 'method not allowed', 'not a POST');
        }
        $settings = Settings::load($this->settingsFile);
        if (!hash_equals($settings->string('api_token'), $request->token)) {
            throw new Rejected(401, 'unauthorised', 'missing or wrong token');
        }
        $payload = $this->read($request);
        ($this->store)($settings)->store($payload);
    }

    private function read(Request $request): Payload
    {
        $body = ($request->body)(self::MAX_BODY_BYTES + 1);
        if (strlen($body) > self::MAX_BODY_BYTES) {
            throw new Rejected(413, 'payload too large', 'body over the limit');
        }
        try {
            return (new PayloadParser($this->now))->parse($body);
        } catch (InvalidPayload $invalid) {
            throw new Rejected(400, 'invalid payload', $invalid->getMessage());
        }
    }

    private function refuse(int $status, string $reply, string $reason): Response
    {
        error_log("cSolaR ingest rejected: $status $reason");

        return Response::error($status, $reply);
    }
}
