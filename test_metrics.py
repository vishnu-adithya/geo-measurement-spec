import unittest
from metrics import jaccard, rbo, noise_floor, variant_similarity, verdict, within_between


class TestMetrics(unittest.TestCase):
    def test_jaccard(self):
        self.assertEqual(jaccard({"a", "b"}, {"b", "c"}), 1 / 3)
        self.assertIsNone(jaccard(set(), set()))
        self.assertEqual(jaccard({"a"}, set()), 0.0)

    def test_rbo(self):
        self.assertAlmostEqual(rbo("abcde", "abcde"), 1.0)
        self.assertEqual(rbo("abcde", "fghij"), 0.0)
        # swapping the top two costs more than swapping the bottom two
        self.assertLess(rbo("abcde", "bacde"), rbo("abcde", "abced"))

    def test_noise_floor(self):
        self.assertAlmostEqual(noise_floor({"d1": {"a", "b"}, "d2": {"a", "b"}, "d3": {"a", "c"}}),
                               (1 + 1 / 3 + 1 / 3) / 3)

    def test_variant_and_verdict(self):
        base = {"d1": {"a", "b", "c"}, "d2": {"a", "b", "c"}}
        var = {"d1": {"x", "y", "a"}, "d2": {"x", "y", "z"}}
        sim = variant_similarity(base, var)
        self.assertAlmostEqual(sim, 0.1)
        self.assertEqual(verdict(sim, floor=0.438), "real")
        self.assertEqual(verdict(0.446, floor=0.438), "noise")

    def test_within_between(self):
        w, b, r = within_between({"n1": [{"a", "b"}, {"a", "b"}], "n2": [{"c"}, {"c"}]})
        self.assertEqual((w, b), (1.0, 0.0))
        self.assertIsNone(r)


if __name__ == "__main__":
    unittest.main()
