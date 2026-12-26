import os


def payload_digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sign_payload(payload: bytes) -> str:
    secret = os.environ.get("WEBHOOK_SIGNING_SECRET")
    if not secret:
        raise RuntimeError("WEBHOOK_SIGNING_SECRET is not set")
    return hashlib.sha256(secret.encode("utf-8") + payload).hexdigest()
