"""Time-domain verification of the exact E8 echo partition."""

from collections import defaultdict
import math
import unittest

from e8_echo import check_archive, echo_census, echo_classes
from e8_proof_engine import E8Structure


def sampled_classes(pilot):
    """Synthesize every channel, reflect the packet, then compare all 16 rotations."""
    groups = defaultdict(set)
    for root in E8Structure.roots():
        samples = []
        for j in range(16):
            theta = math.tau * j / 16
            wave = sum(
                x * math.cos(k * theta) + y * math.sin(k * theta)
                for k, (x, y) in enumerate(zip(root[::2], root[1::2]), 1)
            )
            if pilot:
                wave += 0.25 * math.cos(pilot * theta)
            samples.append(math.sqrt(2) * wave)
        echo = tuple(round(x + samples[j - 8], 9) for j, x in enumerate(samples))
        groups[min(echo[s:] + echo[:s] for s in range(16))].add(root)
    return {frozenset(labels) for labels in groups.values()}


class EchoTests(unittest.TestCase):
    def test_every_class_matches_sampled_waveforms(self):
        for pilot in (None, 5, 6, 7):
            with self.subTest(pilot=pilot):
                classes = echo_classes(pilot)
                self.assertEqual(sum(map(len, classes)), 240)
                self.assertEqual(classes, sampled_classes(pilot))

    def test_canceled_pilots(self):
        plain = echo_classes()
        self.assertEqual(len(plain), 13)
        self.assertEqual(echo_census()["classes_by_size"], {4: 6, 24: 1, 32: 6})
        for pilot in (5, 7):
            self.assertEqual(echo_classes(pilot), plain)
        with self.assertRaises(ValueError):
            echo_classes(4)

    def test_sixth_pilot_distinguishes_exactly_the_visible_coordinates(self):
        projected = defaultdict(set)
        for root in E8Structure.roots():
            projected[(root[2], root[3], root[6], root[7])].add(root)
        self.assertEqual(len(projected), 49)
        self.assertEqual(echo_classes(6), {frozenset(v) for v in projected.values()})
        self.assertEqual(echo_census(6)["classes_by_size"], {1: 24, 8: 24, 24: 1})

    def test_archive_check(self):
        roots = list(reversed(E8Structure.roots()))
        row = {"id": "ECH-02", "results": {"bare": 13, "pilot": 13}}
        archive = {"e8_reproduction": {"roots": roots}, "echo_path_tests": [row]}
        reports = [echo_census(k) for k in (None, 5)]
        check_archive(archive, reports)
        for field in ("bare", "pilot"):
            row["results"][field] = 14
            with self.assertRaisesRegex(ValueError, "ECH-02 " + field):
                check_archive(archive, reports)
            row["results"][field] = 13
        for records in ([], [row, row]):
            with self.assertRaisesRegex(ValueError, "exactly one ECH-02"):
                check_archive(dict(archive, echo_path_tests=records), reports)
        roots[0] = roots[1]
        with self.assertRaisesRegex(ValueError, "catalog"):
            check_archive(archive, reports)


if __name__ == "__main__":
    unittest.main()
