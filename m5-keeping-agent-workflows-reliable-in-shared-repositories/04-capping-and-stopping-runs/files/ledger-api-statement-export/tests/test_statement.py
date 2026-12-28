import time
import unittest

from statement import export

ENTRIES = [{"date": "2026-12-01", "amount": 1250}, {"date": "2026-12-02", "amount": -300}]


class StatementTests(unittest.TestCase):
    def test_export_shows_two_decimals_and_currency(self):
        self.assertEqual(export(ENTRIES, "USD")[-1], "Balance,9.50 USD")

    def test_export_matches_partner_feed(self):
        # Waits for the partner sandbox to publish the day's feed.
        time.sleep(210)
        self.assertEqual(export(ENTRIES, "EUR")[0], "2026-12-01,12.50 EUR")
