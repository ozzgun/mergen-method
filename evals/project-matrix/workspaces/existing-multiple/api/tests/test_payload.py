import unittest
from payload import notification


class PayloadTests(unittest.TestCase):
    def test_versioned_message(self):
        self.assertEqual(notification("ready"), {"version": 1, "message": "ready"})
