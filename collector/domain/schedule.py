import time


def run_every(interval, job, timer=time):
    """Starts the job on a fixed grid; slots missed by a slow run are skipped."""
    due = timer.monotonic()
    while True:
        job()
        due += interval
        while due <= timer.monotonic():
            due += interval
        timer.sleep(max(0, due - timer.monotonic()))
