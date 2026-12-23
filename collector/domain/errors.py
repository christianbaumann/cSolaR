class Unavailable(Exception):
    """A source gave no usable answer. The message is safe to log."""


class DeliveryFailed(Exception):
    """The website did not store a payload. The message is safe to log."""

    def __init__(self, reason, status=None, unreachable=False):
        super().__init__(reason)
        self.status, self.unreachable = status, unreachable


class BufferFailed(Exception):
    """The buffer on disk cannot be used. The message is safe to log."""
