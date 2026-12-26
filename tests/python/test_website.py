"""The website under test itself."""

import os
import time
import urllib.request

SHOW = "<?php echo (require __DIR__ . '/../src/config.php')['api_token'];"


def shown_token(website):
    with urllib.request.urlopen(website.base + "show.php", timeout=10) as response:
        return response.read().decode()


def test_rewritten_settings_apply_to_the_next_request(website):
    (website.web / "public/show.php").write_text(SHOW)
    website.set_token("first")
    # OPcache takes only files older than 2 s.
    past = time.time() - 60
    os.utime(website.web / "src/config.php", (past, past))
    assert shown_token(website) == "first"

    website.set_token("second")

    assert shown_token(website) == "second"
