import unittest

from ledger import balance


class BalanceTests(unittest.TestCase):
    def test_balance_adds_entries(self):
        self.assertEqual(balance([{"amount": 500}, {"amount": -200}]), 300)

    def test_balance_of_no_entries_is_zero(self):
        self.assertEqual(balance([]), 0)


if __name__ == "__main__":
    unittest.main()
