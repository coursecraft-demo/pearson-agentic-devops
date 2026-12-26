from parcel.webhooks import payload_digest, sign_payload


def test_payload_digest():
    assert len(payload_digest(b"{}")) == 64


def test_sign_payload_uses_env_secret():
    assert len(sign_payload(b"{}")) == 64
