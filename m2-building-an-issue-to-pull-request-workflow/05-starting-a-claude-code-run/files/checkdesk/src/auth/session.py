"""Session tokens for signed-in checkdesk users."""

import secrets


def create_session(email):
    """Return a new session for the given email address."""
    return {"email": email, "token": secrets.token_hex(16)}
