import unittest
from math import exp
import numpy as np
from transport import slab, binomial_se


class Slab(unittest.TestCase):
    def test_vacuum(self):
        self.assertEqual(slab(0, 1, 100).direct, 100)

    def test_absorption_only(self):
        result = slab(1, 0, 100000)
        p = exp(-1)
        self.assertEqual(result.reflected + result.scattered, 0)
        self.assertLess(abs(result.direct / 100000 - p), 5 * binomial_se(p, 100000))

    def test_conservative_scattering(self):
        result = slab(2, 1, 10000)
        self.assertEqual(result.absorbed, 0)
        self.assertEqual(result.packets, 10000)
        self.assertGreater(result.reflected, 0)

    def test_direct_beam_independent_of_albedo(self):
        self.assertEqual(slab(0.7, 0, 800).direct, slab(0.7, 0.9, 800).direct)

    def test_reproducibility(self):
        self.assertEqual(slab(1, 0.7, 2500), slab(1, 0.7, 2500))

    def test_truncation(self):
        with self.assertRaises(RuntimeError):
            slab(50, 1, 100, limit=1)

    def test_physical_domain(self):
        for args in (
            (-1, 0, 10),
            (0, -0.2, 10),
            (1, 1.01, 100),
            (1, 0.9, 0),
            (np.nan, 1, 50),
        ):
            with self.assertRaises(ValueError):
                slab(*args)
