"""Press a key and retry until the screen matches."""

import time
from typing import Callable

from pkbt.assert_log import retry_loop, set_retry_attempt
from pkbt.console import callable_name, for_console
from pkbt.input.key_event import KeyEvent
from pkbt.input.key_event_type import KeyEventType
from pkbt.input.key_type import KeyType
from pkbt.session.instances import InstanceFrozen, InstanceSlot

# Bot may not process inputs when several mGBA instances are running in parallel.
# It will attempt to detect this and retry the action up to MAX_TRIES times.
MAX_TRIES = 3


class RetryAbandoned(Exception):
    """Gave up on a retry loop; must bubble out of attempt() so the next call can soft-reset."""


def press_wait_until(slot: InstanceSlot, key: KeyType, time_before_assertion: float, assertion: Callable[[], None], max_tries: int | None=MAX_TRIES):
    """Sequentially:
    - Presses the given key
    - Waits for the given time
    - Asserts the given condition

    If the assertion fails, repeats the process up to max_tries times.
    max_tries=None means keep trying.
    """
    def press_and_assert():
        slot.orch.client.execute_event(KeyEvent(KeyEventType.PUSH, key))
        time.sleep(time_before_assertion)
        assertion()
    press_and_assert.__name__ = f"{key.name} {callable_name(assertion)}"
    retry(slot, press_and_assert, max_tries=max_tries)

def retry(slot: InstanceSlot, callback, timer: float=1.5, max_tries: int | None=MAX_TRIES):
    """Run callback until it succeeds.

    max_tries is how many attempts are allowed. None means keep trying forever. Omit entirely for default of MAX_TRIES.
    RetryAbandoned and InstanceFrozen always propagate so nested retries cannot swallow a bail-out.
    """
    tries = 1
    has_previosuly_failed = False
    with retry_loop(callback.__name__):
        while max_tries is None or tries <= max_tries:
            slot.abort_if_frozen()
            set_retry_attempt(tries)
            try:
                callback()
                if has_previosuly_failed:
                    print(f"[{slot.idx}] Successfully completed {callback.__name__} after {tries} tries")
                return # Success
            except (InstanceFrozen, RetryAbandoned):
                raise
            except Exception as e:
                print(f"[{slot.idx}] Retrying {callback.__name__} after {tries} failure(s): {for_console(e)}")
                has_previosuly_failed = True
                time.sleep(timer)
                tries += 1
        raise RetryAbandoned(
            f"[{slot.idx}] Abandoned {callback.__name__} after {max_tries} tries; "
            f"next attempt will soft-reset slot {slot.idx}"
        )
