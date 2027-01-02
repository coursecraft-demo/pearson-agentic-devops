import unittest

from src.handlers.ledger import load_settings


class LedgerTest(unittest.TestCase):
    def test_settings_include_default_currency(self):
        self.assertIn("default_currency", load_settings())
