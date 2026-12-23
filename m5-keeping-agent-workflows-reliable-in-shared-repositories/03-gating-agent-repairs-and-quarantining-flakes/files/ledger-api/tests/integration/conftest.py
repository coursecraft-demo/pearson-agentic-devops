import os
import queue
import threading
import time

import pytest


class SettlementSandbox:
    """In-process stand-in for the payment processor's settlement webhook sender."""

    def __init__(self, delay_seconds: float):
        self._delay_seconds = delay_seconds
        self._callbacks: queue.Queue = queue.Queue()

    def submit(self, batch: dict) -> None:
        def deliver() -> None:
            time.sleep(self._delay_seconds)
            self._callbacks.put({**batch, "status": "posted"})

        threading.Thread(target=deliver, daemon=True).start()

    def wait_for_callback(self, timeout: float):
        try:
            return self._callbacks.get(timeout=timeout)
        except queue.Empty:
            return None


def _callback_delay_seconds() -> float:
    # Course demo fixture: on a pull request branch's first CI attempt the sandbox answers
    # after the test's deadline, reproducing the intermittent timeout this repository's
    # demos are about. Reruns and local runs answer promptly.
    first_attempt = os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
    flaky_branch = os.environ.get("GITHUB_HEAD_REF") in {"fix/ledger-doc", "feat/ledger-export"}
    return 3.0 if first_attempt and flaky_branch else 0.2


@pytest.fixture
def settlement_sandbox():
    return SettlementSandbox(_callback_delay_seconds())
