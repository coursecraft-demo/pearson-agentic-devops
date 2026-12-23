from ledger_api.export import export_batches_csv


def test_export_batches_csv_formats_header_and_row():
    batches = [{"batch_id": "stl_2041", "currency": "USD", "amount_cents": 1250000}]
    assert export_batches_csv(batches) == "batch_id,currency,amount_cents\nstl_2041,USD,1250000\n"
