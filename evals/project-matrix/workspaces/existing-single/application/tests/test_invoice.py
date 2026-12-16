import unittest
from invoice import total_cents


class InvoiceTests(unittest.TestCase):
    def test_total_and_empty(self):
        self.assertEqual(total_cents([125, 75]), 200)
        self.assertEqual(total_cents([]), 0)

    def test_invalid_amounts(self):
        for value in (-1, 1.5, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                total_cents([value])
