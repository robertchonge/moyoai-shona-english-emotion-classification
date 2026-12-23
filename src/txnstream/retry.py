import time


def retry(
    fn,
    attempts=5,
    base_delay=0.5,
    factor=2.0,
    max_delay=10.0,
    exceptions=(Exception,),
    sleep=time.sleep,
    on_retry=None,
):
    """Call fn, retrying with exponential backoff when it raises one of `exceptions`."""
    delay = base_delay
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except exceptions as exc:
            if attempt == attempts:
                raise
            if on_retry:
                on_retry(attempt, exc, delay)
            sleep(delay)
            delay = min(delay * factor, max_delay)
