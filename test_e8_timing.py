"""Independent coordinate and time-domain checks for the finite E8 experiment."""

import cmath
from itertools import combinations, product
import math
import unittest

from e8_proof_engine import E8Structure
from e8_timing import (
    _bispectrum, _mixed_numerators, _shifted_root, check_archive, mixed_census, timing_census,
)


class RootTests(unittest.TestCase):
    def test_simple_root_gram(self):
        edges = {(1, 3), (2, 4), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)}
        self.assertEqual(len(E8Structure.SIMPLE_ROOTS), 8)
        for i, x in enumerate(E8Structure.SIMPLE_ROOTS, 1):
            self.assertEqual(len(x), 8)
            for j, y in enumerate(E8Structure.SIMPLE_ROOTS, 1):
                expected = 2 if i == j else -int(tuple(sorted((i, j))) in edges)
                self.assertEqual(sum(a * b for a, b in zip(x, y)), expected)

    def test_reflections_match_both_signed_families(self):
        integers = set()
        for i, j in combinations(range(8), 2):
            for a, b in product((-1, 1), repeat=2):
                vector = [0] * 8
                vector[i], vector[j] = a, b
                integers.add(tuple(vector))
        halves = {x for x in product((-0.5, 0.5), repeat=8) if x.count(-0.5) % 2 == 0}
        self.assertEqual((len(integers), len(halves)), (112, 128))
        self.assertEqual(E8Structure.roots(), tuple(sorted(integers | halves)))


class TimingTests(unittest.TestCase):
    def test_two_reflections_and_power_pairs(self):
        first = _mixed_numerators((-1, -1, 0, 0, 0, 0, 0, 0))
        self.assertEqual(first, (-3216, -304, 1832, -2584, -1064, 2144, -1392, 2328))
        result = mixed_census()
        self.assertEqual(result["antipodal_power_pairs"], 120)
        self.assertEqual(result["power_denominator"], 2**24)
        self.assertEqual(result["minimum_power_numerators"], [43520, 83968, 96832, 120640])
        self.assertEqual(result["imaginary_gap_numerator"], 2035712)
        self.assertEqual(result["bispectrum_denominator"], 2**36)

    def test_mixed_bispectrum_with_fractional_delay(self):
        rotation = cmath.exp(1j * math.pi / 7)
        signatures = set()
        for root in E8Structure.roots():
            v = _mixed_numerators(root)
            z1 = complex(*v[:2]) / 4096
            z2 = complex(*v[2:4]) / 4096
            signature = complex(*_bispectrum(v)) / 4096**3
            delayed = (z1 * rotation)**2 * (z2 * rotation**2).conjugate()
            self.assertLess(abs(delayed - signature), 1e-14)
            signatures.add(signature)
        self.assertEqual(len(signatures), 240)

    def test_against_all_right_shifted_waveforms(self):
        basis = [[math.sqrt(2) * f(math.tau * k * j / 16)
                  for k in range(1, 5) for f in (math.cos, math.sin)]
                 for j in range(16)]
        packets = {
            tuple(round(sum(a * b for a, b in zip(x, row)), 9) for row in basis): x
            for x in E8Structure.roots()
        }
        self.assertEqual(len(packets), 240)
        for packet, x in packets.items():
            for s in range(16):
                observed = packets.get(packet[-s:] + packet[:-s])
                self.assertEqual(_shifted_root(x, s), observed, (x, s))

    def test_timing_and_pilots(self):
        plain = timing_census()
        self.assertEqual(plain["shift_rows"][4], [4, 240, 4, 236])
        self.assertEqual(plain["classes_by_size"], {4: 60})
        for k in (5, 7):
            self.assertEqual(timing_census(k)["classes_by_size"], {1: 240})
        self.assertEqual(timing_census(6)["classes_by_size"], {1: 24, 2: 108})
        with self.assertRaises(ValueError):
            timing_census(4)

    def test_archive_check_detects_drift(self):
        reports = [timing_census(k) for k in (None, 5, 6, 7)]
        records = [
            {"id": "PKT-07", "rows": list(reports[0]["shift_rows"])},
            {"id": "PKT-08", "class_size": 4, "classes": 60},
            {"id": "PKT-09", "rows": [[5, 1, 240, 1], [6, 2, 132, 2], [7, 1, 240, 1]]},
        ]
        roots = list(E8Structure.roots())
        archive = {"e8_reproduction": {"roots": roots}, "harmonic_packet_tests": records}
        check_archive(archive, reports)
        records[0]["rows"][4] = [4, 240, 240, 0]
        with self.assertRaisesRegex(ValueError, "PKT-07"):
            check_archive(archive, reports)
        roots[0] = roots[1]
        with self.assertRaisesRegex(ValueError, "catalog"):
            check_archive(archive, reports)


if __name__ == "__main__":
    unittest.main()
