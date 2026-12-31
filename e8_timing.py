"""Exact label collisions for the Sounds to Matter 16-sample E8 experiment."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from e8_proof_engine import E8Structure


def _mixed_numerators(root):
    """Return 4096 times the row vector root H(U) H(W), using integer products."""
    vector = tuple(int(2 * x) for x in root)
    # Squared normal lengths are 64 and 128. Apply 32 H(U), then 64 H(W).
    for v in ((2, -3, -1, -2, -5, 1, 2, 4), (-2, -6, -3, 5, 3, -4, 2, -5)):
        scale = sum(x * x for x in v) // 2
        dot = sum(x * y for x, y in zip(vector, v))
        vector = tuple(scale * x - dot * y for x, y in zip(vector, v))
    return vector


def _bispectrum(vector):
    """Real and imaginary numerators of z1² times the conjugate of z2."""
    x, y, a, b = vector[:4]
    re, im = x * x - y * y, 2 * x * y
    return re * a + im * b, im * a - re * b


def mixed_census():
    """Certify the follow-up design for any real circular delay, without a pilot."""
    groups = defaultdict(list)
    signatures = set()
    for root in E8Structure.roots():
        vector = _mixed_numerators(root)
        powers = tuple(a * a + b * b for a, b in zip(vector[::2], vector[1::2]))
        if sum(powers) != 2 * 4096**2 or not all(powers[:2]):
            raise ValueError("Unexpected energy or missing first or second harmonic")
        groups[powers].append(vector)
        signatures.add(_bispectrum(vector))

    # A delay preserves powers. To relate antipodes it would need both
    # exp(iθ) = -1 and exp(2iθ) = -1, which is impossible.
    if len(groups) != 120 or any(
        len(pair) != 2 or pair[0] != tuple(-x for x in pair[1]) for pair in groups.values()
    ):
        raise ValueError("Expected 120 antipodal pairs")
    if len(signatures) != 240:
        raise ValueError("The first two harmonics have a bispectrum collision")
    imaginary = sorted(im for re, im in signatures)
    return {
        "antipodal_power_pairs": len(groups),
        "power_denominator": 4096**2,
        "minimum_power_numerators": [min(p[k] for p in groups) for k in range(4)],
        "distinct_bispectra": len(signatures),
        "imaginary_gap_numerator": min(b - a for a, b in zip(imaginary, imaginary[1:])),
        "bispectrum_denominator": 4096**3,
    }


def _shifted_root(root, shift):
    """Rotate coefficient pairs for a right shift, or return None off catalog."""
    rotated = []
    for k in range(1, 5):
        x, y = root[2 * k - 2:2 * k]
        turns, remainder = divmod(k * shift, 4)
        # At a given nonzero radius the allowed points form a square.
        if remainder and (x or y):
            return None
        for _ in range(turns % 4):
            x, y = -y, x
        rotated.extend((x, y))
    return tuple(rotated)


def timing_census(pilot=None):
    """Classify E8 labels under unknown integer start, optionally fixing a pilot."""
    if pilot not in (None, 5, 6, 7):
        raise ValueError("Use no pilot or a separate harmonic in {5, 6, 7}")
    roots = set(E8Structure.roots())
    shifts = [s for s in range(16) if pilot is None or (pilot * s) % 16 == 0]
    matches, fixed = Counter(), Counter()
    classes = set()
    for root in roots:
        labels = set()
        for shift in shifts:
            target = _shifted_root(root, shift)
            if target in roots:
                labels.add(target)
                matches[shift] += 1
                fixed[shift] += target == root
        classes.add(frozenset(labels))

    return {
        "pilot": pilot,
        "allowed_shifts": shifts,
        "classes": len(classes),
        "classes_by_size": dict(sorted(Counter(map(len, classes)).items())),
        # PKT-07 columns: shift, matches, unchanged, relabeled.
        "shift_rows": [[s, matches[s], fixed[s], matches[s] - fixed[s]] for s in shifts],
    }


def check_archive(archive, reports):
    """Compare independently generated roots and counts with PKT-07 through PKT-09."""
    stored = list(map(tuple, archive["e8_reproduction"]["roots"]))
    if tuple(sorted(stored)) != E8Structure.roots():
        raise ValueError("Archive root catalog differs from the reflection closure")
    records = {row["id"]: row for row in archive["harmonic_packet_tests"]}
    plain = reports[0]
    if records["PKT-07"]["rows"] != plain["shift_rows"]:
        raise ValueError("PKT-07 shift counts differ")
    grouping = records["PKT-08"]
    if plain["classes_by_size"] != {grouping["class_size"]: grouping["classes"]}:
        raise ValueError("PKT-08 timing classes differ")
    rows = [[r["pilot"], len(r["allowed_shifts"]), r["classes"], max(r["classes_by_size"])]
            for r in reports[1:]]
    if rows != records["PKT-09"]["rows"]:
        raise ValueError("PKT-09 pilot counts differ")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Compare with local sounds-to-matter.json")
    parser.add_argument("--mixed", action="store_true", help="Check the two-reflection follow-up")
    args = parser.parse_args()
    if args.archive or not args.mixed:
        reports = [timing_census(k) for k in (None, 5, 6, 7)]
    if args.archive:
        check_archive(json.loads(args.archive.read_text(encoding="utf-8")), reports)
    print(json.dumps(mixed_census() if args.mixed else reports))
