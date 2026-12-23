import pytest


def test_settlement_webhook(settlement_sandbox):
    batch = {"batch_id": "stl_2041", "currency": "USD", "amount_cents": 1250000}
    settlement_sandbox.submit(batch)

    received = settlement_sandbox.wait_for_callback(timeout=2.0)

    if received is None:
        pytest.fail("settlement webhook did not arrive within 2 seconds")
    assert received["batch_id"] == "stl_2041"
    assert received["status"] == "posted"
