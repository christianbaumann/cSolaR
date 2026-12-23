"""JSON over HTTP with a time limit. Redirects are refused, so a token stays with its host."""

import json
import urllib.error
import urllib.request
from http.client import HTTPException

TIMEOUT_SECONDS = 10
MAX_REPLY_BYTES = 20_000_000


class HttpFailed(Exception):
    """The message never holds a header, a body or a URL."""

    def __init__(self, reason, status=None, unreachable=False):
        super().__init__(reason)
        self.status, self.unreachable = status, unreachable


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def fetch_json(url, headers=None, data=None):
    request = urllib.request.Request(url, data, headers or {})
    try:
        with _OPENER.open(request, timeout=TIMEOUT_SECONDS) as response:
            return json.loads(response.read(MAX_REPLY_BYTES))
    except (OSError, HTTPException, ValueError) as error:
        raise _failure(error) from None


def _failure(error):
    if isinstance(error, urllib.error.HTTPError):
        return HttpFailed(f"refused with HTTP {error.code}", status=error.code)
    if isinstance(error, ValueError):
        return HttpFailed("unexpected reply")
    cause = getattr(error, "reason", type(error).__name__)
    return HttpFailed(f"unreachable ({cause})", unreachable=True)
