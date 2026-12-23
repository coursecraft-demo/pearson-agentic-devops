import unittest
from src.handlers.ledger import list_entries, load_settings


class TestLedgerHandler(unittest.TestCase):
    def test_load_settings(self):
        settings = load_settings()
        self.assertEqual(settings["service"], "ledger-api")

    def test_list_entries_respects_default_limit(self):
        entries = list(range(150))
        self.assertEqual(len(list_entries(entries)), 100)


if __name__ == "__main__":
    unittest.main()
