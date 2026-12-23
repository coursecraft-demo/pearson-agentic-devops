"""Login handling for checkdesk."""

from src.auth.session import create_session


def normalize_email(email):
    """Lowercase the domain part of an email address."""
    local, domain = email.strip().split("@")
    return f"{local}@{domain.lower()}"


def login(email, password):
    """Return the result of a login attempt."""
    address = normalize_email(email)
    if not password:
        return {"ok": False, "error": "Password is required"}
    return {"ok": True, "session": create_session(address)}
