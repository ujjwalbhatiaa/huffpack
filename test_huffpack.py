import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import huffpack


class RoundTrip(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(huffpack.decode(huffpack.encode(b"")), b"")

    def test_single_symbol(self):
        self.assertEqual(huffpack.decode(huffpack.encode(b"aaaaaa")), b"aaaaaa")

    def test_text(self):
        data = b"abracadabra alakazam"
        self.assertEqual(huffpack.decode(huffpack.encode(data)), data)

    def test_random_bytes(self):
        rng = random.Random(7)
        for n in (1, 2, 10, 500):
            data = bytes(rng.randrange(256) for _ in range(n))
            self.assertEqual(huffpack.decode(huffpack.encode(data)), data)

    def test_deterministic(self):
        d = b"mississippi river"
        self.assertEqual(huffpack.encode(d), huffpack.encode(d))

    def test_skewed_input_shrinks(self):
        data = b"a" * 1000 + b"b" * 10 + b"c" * 5
        self.assertLess(len(huffpack.encode(data)), len(data) // 4)

    def test_prefix_free(self):
        codes = huffpack.build_codes(b"the quick brown fox jumps over the lazy dog")
        vals = list(codes.values())
        for i, a in enumerate(vals):
            for j, b in enumerate(vals):
                if i != j:
                    self.assertFalse(b.startswith(a))

    def test_bad_magic(self):
        with self.assertRaises(ValueError):
            huffpack.decode(b"nope")

    def test_truncated(self):
        blob = huffpack.encode(b"hello world")
        with self.assertRaises(ValueError):
            huffpack.decode(blob[:-3])


class Cli(unittest.TestCase):
    def test_cli_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            src, mid, out = (os.path.join(d, n) for n in ("a", "b", "c"))
            with open(src, "wb") as f:
                f.write(b"hello hello hello")
            self.assertEqual(huffpack.main(["encode", src, mid]), 0)
            self.assertEqual(huffpack.main(["decode", mid, out]), 0)
            with open(out, "rb") as f:
                self.assertEqual(f.read(), b"hello hello hello")

    def test_cli_usage(self):
        self.assertEqual(huffpack.main(["bogus"]), 2)


if __name__ == "__main__":
    unittest.main()
