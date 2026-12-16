import unittest
from reader import read_notification


class ReaderTests(unittest.TestCase):
    def test_current_version(self):
        self.assertEqual(read_notification({"version": 1, "message": "ready"}), "ready")

    def test_unknown_version(self):
        with self.assertRaises(ValueError):
            read_notification({"version": 2, "text": "ready"})
