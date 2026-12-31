"""Exact ECH-02 classes for an equal-gain echo eight samples into a 16-sample cycle."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from e8_proof_engine import E8Structure


def _turn(x, y, quarters):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[quarters % 4]


def echo_classes(pilot=None):
    """Partition the roots by echoed waveform up to integer circular shifts."""
    if pilot not in (None, 5, 6, 7):
        raise ValueError("Use no pilot or a separate harmonic in {5, 6, 7}")

    # The echo factor 1 + (-1)^k cancels every odd harmonic, including pilots.
    # A surviving pilot at k permits only starts with k*s = 0 modulo 16.
    reference = pilot if pilot and pilot % 2 == 0 else 0
    shifts = [s for s in range(16) if reference * s % 16 == 0]
    groups = defaultdict(set)
    for root in E8Structure.roots():
        # The doubled cosine/sine coefficients of harmonics 2 and 4 are integers.
        a, b, c, d = (int(2 * x) for x in root[2:4] + root[6:8])
        # Harmonic 2 turns s/2 quarters. At each nonzero radius the possible
        # pairs form a square, so an odd s cannot reach another such pair.
        # A zero pair admits every s. Harmonic 4 always turns s quarters.
        key = min(
            _turn(a, b, s // 2) + _turn(c, d, s)
            for s in shifts if s % 2 == 0 or (a, b) == (0, 0)
        )
        groups[key].add(root)
    return {frozenset(labels) for labels in groups.values()}


def echo_census(pilot=None):
    """Count distinguishable classes and the number of labels in each."""
    classes = echo_classes(pilot)
    sizes = Counter(map(len, classes))
    return {
        "pilot": pilot,
        "classes": len(classes),
        "classes_by_size": dict(sorted(sizes.items())),
    }


def check_archive(archive, reports):
    """Compare only the root catalog and the two conditions recorded in ECH-02."""
    stored = archive.get("e8_reproduction", {}).get("roots", [])
    if tuple(sorted(map(tuple, stored))) != E8Structure.roots():
        raise ValueError("Archive root catalog differs from the reflection closure")
    rows = [r for r in archive.get("echo_path_tests", []) if r.get("id") == "ECH-02"]
    if len(rows) != 1:
        raise ValueError("Expected exactly one ECH-02 record")
    counts = {r["pilot"]: r["classes"] for r in reports}
    for field, pilot in (("bare", None), ("pilot", 5)):
        if rows[0].get("results", {}).get(field) != counts[pilot]:
            raise ValueError(f"ECH-02 {field} count differs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Check a local sounds-to-matter.json")
    args = parser.parse_args()
    reports = [echo_census(k) for k in (None, 5, 6, 7)]
    if args.archive:
        try:
            check_archive(json.loads(args.archive.read_text(encoding="utf-8")), reports)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    print(json.dumps(reports, indent=2))
