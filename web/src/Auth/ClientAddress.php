<?php

declare(strict_types=1);

namespace cSolaR\Auth;

/** What failed logins are counted by: an IPv4 address or an IPv6 /64 network. */
final class ClientAddress
{
    private const string MAPPED_IPV4 = "\0\0\0\0\0\0\0\0\0\0\xff\xff";

    private const int NETWORK_BYTES = 8;

    public static function group(string $address): string
    {
        if (filter_var($address, FILTER_VALIDATE_IP) === false) {
            return 'unknown';
        }
        $bytes = (string) inet_pton($address);

        return strlen($bytes) === 16 ? self::groupLong($bytes) : $address;
    }

    private static function groupLong(string $bytes): string
    {
        if (str_starts_with($bytes, self::MAPPED_IPV4)) {
            return (string) inet_ntop(substr($bytes, strlen(self::MAPPED_IPV4)));
        }
        $network = substr($bytes, 0, self::NETWORK_BYTES);

        return (string) inet_ntop(str_pad($network, strlen($bytes), "\0"));
    }
}
