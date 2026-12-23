class Unavailable(Exception):
    """A source gave no usable answer. The message is safe to log."""


class DeliveryFailed(Exception):
    """The website did not store a payload. The message is safe to log."""
