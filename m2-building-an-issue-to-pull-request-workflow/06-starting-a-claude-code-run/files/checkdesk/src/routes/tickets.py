"""Ticket routes for checkdesk."""

PRIORITIES = ("low", "normal", "high", "urgent")


def triage(ticket):
    """Return the queue a new ticket goes to."""
    if ticket.get("priority") in ("high", "urgent"):
        return "on-call"
    return "backlog"
