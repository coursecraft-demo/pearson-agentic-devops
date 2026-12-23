from ledger_api.settlement import Ledger, apply_settlement


def test_settlement_posts_amount():
    ledger = Ledger("m_100")
    assert apply_settlement(ledger, {"batch_id": "stl_1", "amount_cents": 5000})
    assert ledger.balance_cents == 5000


def test_settlement_is_idempotent():
    ledger = Ledger("m_100")
    apply_settlement(ledger, {"batch_id": "stl_1", "amount_cents": 5000})
    assert not apply_settlement(ledger, {"batch_id": "stl_1", "amount_cents": 5000})
    assert ledger.balance_cents == 5000


def test_settlements_accumulate():
    ledger = Ledger("m_100")
    apply_settlement(ledger, {"batch_id": "stl_1", "amount_cents": 5000})
    apply_settlement(ledger, {"batch_id": "stl_2", "amount_cents": 2500})
    assert ledger.balance_cents == 7500
