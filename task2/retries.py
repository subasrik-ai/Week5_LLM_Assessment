import logging, random
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception
logger = logging.getLogger(__name__)

class HTTPStatusError(Exception):
    def __init__(self, status_code):
        self.status_code = status_code
        super().__init__(f"HTTP {status_code}")

def retryable(exc):
    return isinstance(exc, HTTPStatusError) and (exc.status_code == 429 or 500 <= exc.status_code <= 599)

def log_before_sleep(retry_state):
    exc = retry_state.outcome.exception()
    delay = retry_state.next_action.sleep if retry_state.next_action else 0
    logger.warning("Attempt %s failed (%s); waiting %.2fs",
                   retry_state.attempt_number, getattr(exc, "status_code", "unknown"), delay)
    print(f"Attempt {retry_state.attempt_number} failed ({getattr(exc, 'status_code', '?')}) -> wait {delay:.2f}s")

@retry(wait=wait_exponential(multiplier=1, min=1, max=8),
       stop=stop_after_attempt(5), retry=retry_if_exception(retryable),
       before_sleep=log_before_sleep, reraise=True)
def reliable_call(call):
    return call()

def retry_demo():
    state = {"calls": 0}
    def flaky():
        state["calls"] += 1
        if state["calls"] < 3:
            raise HTTPStatusError(429)
        return "success"
    fast = reliable_call.retry_with(wait=wait_exponential(multiplier=0.01, min=0.01, max=0.02))
    return fast(flaky), state["calls"]
