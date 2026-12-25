import unittest
import numpy as np
from engine import Registry, Detector, Scan, SAMPLES, VOTES


class Checks(unittest.TestCase):
    def setUp(self):
        self.book = Registry(":memory:")
        self.addCleanup(self.book.db.close)
        self.sample = np.random.default_rng(3).integers(0,256,(128,128),dtype=np.uint8)

    def test_blank(self):
        self.assertIsNone(Detector().read(np.zeros((420,560,3),np.uint8))[0])

    def test_registration(self):
        self.book.register("Tra", [self.sample]*SAMPLES)
        self.assertEqual(self.book.match(self.sample), "Tra")
        self.assertIsNone(self.book.match(np.zeros_like(self.sample)))
        with self.assertRaises(ValueError):
            self.book.register("tra", [self.sample]*SAMPLES)

    def test_logs(self):
        self.book.register("Tra", [self.sample]*SAMPLES)
        self.book.log(None)
        self.book.log("Tra")
        self.assertEqual(self.book.history()[0][2], "Granted")
        self.book.remove("Tra")
        self.assertIsNone(self.book.match(self.sample))
        self.assertEqual(len(self.book.history()), 1)
        self.assertEqual(self.book.history()[0][2], "Denied")
        self.book.clear()
        self.assertFalse(self.book.history())

    def test_consecutive(self):
        scan = Scan()
        for _ in range(VOTES-1):
            self.assertFalse(scan.vote("Tra"))
        self.assertFalse(scan.vote(None))
        for _ in range(VOTES-1):
            self.assertFalse(scan.vote("Tra"))
        self.assertTrue(scan.vote("Tra"))
        scan.reset()
        self.assertEqual(scan.count, 0)
