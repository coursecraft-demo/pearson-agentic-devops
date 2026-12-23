"""Export posted settlement batches for the finance team's month-end reconciliation."""

import csv
import io

FIELDS = ["batch_id", "currency", "amount_cents"]


def export_batches_csv(batches: list[dict]) -> str:
    """Return posted settlement batches as CSV, one row per batch."""
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(batches)
    return out.getvalue()
