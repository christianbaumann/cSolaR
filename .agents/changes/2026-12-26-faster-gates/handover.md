# Handover, 2026-12-27

All tasks 01 to 06 are done and merged to `main` with PR #4. Nothing is paused.

Open, not blocking:

- Measure `pre-push` wall times on an idle machine; the estimate of "a little over 1 min" was not met.
- All checkouts build the image tag `csolar-hosting`, now possibly at once.
- A commit made in a checkout while its push waits is tested, but not pushed.
- Branches made before PR #4 still use `csolar_test`, port 8765 and `tests.lock`.
- Deletable: clone `/private/tmp/claude-501/s/141723426138/scratchpad/t02-second`.
