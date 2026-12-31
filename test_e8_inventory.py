"""Regression checks for the committed bibliography snapshots."""

import json
import subprocess
import sys
import unittest

from e8_inventory import ROOT, SOURCES, inventory, paper_list


class InventoryTests(unittest.TestCase):
    def test_sources_stay_separate(self):
        result = inventory()
        summary = result["summary"]
        self.assertEqual(summary["distinct_names_by_source"],
                         {"analysis": 99, "index": 31, "graph": 35, "extractor": 95})
        self.assertEqual(summary["analysis_extensions"], {".pdf": 98, ".ps": 1})
        self.assertEqual(len(result["files"]), 101)
        extra = {name: row["suggested_analysis_names"] for name, row in result["files"].items()
                 if "analysis" not in row["sources"]}
        self.assertEqual(extra, {
            "PDG - Review of Particle Physics.pdf (76MB)": ["PDG - Review of Particle Physics.pdf"],
            "Doran, Lasenby - Geometric Algebra for Physicists.pdf": [
                "Doran, Lasenby - Geometric Algebra for Physicists (2003).pdf"],
        })

    def test_unresolved_edges_are_preserved(self):
        result = inventory()
        source = json.loads((ROOT / SOURCES["graph"]).read_text(encoding="utf-8"))
        self.assertEqual(result["edges"], source["knowledge_graph"]["edges"])
        self.assertEqual(len(result["missing_targets"]), 22)
        self.assertEqual(result["summary"]["edges_missing_target"], 27)
        subset = inventory("brst")
        self.assertEqual(subset["missing_targets"]["Gauge Theory"]["suggested_node_ids"],
                         ["GaugeTheory"])
        self.assertEqual(inventory("E6")["missing_targets"]["E6"]["suggested_node_ids"], [])

    def test_name_and_filename_search(self):
        hit = inventory("rIcHtEr")["files"]
        self.assertEqual(hit, inventory("0704.3091.PDF")["files"])
        self.assertEqual(hit["0704.3091.pdf"]["sources"]["extractor"], ["Geometric structures"])
        self.assertNotIn("public_record", inventory("1103922136")["files"]["1103922136.pdf"])
        self.assertEqual(inventory("no-such-paper")["files"], {})

    def test_extractor_parsed_as_data(self):
        self.assertEqual(paper_list("raise RuntimeError()\nPAPERS = [('x', 'y')]"), [('x', 'y')])
        with self.assertRaises(ValueError):
            paper_list("PAPERS = list()")

    def test_cli_from_outside_the_checkout(self):
        output = subprocess.check_output([sys.executable, "-B", str(ROOT / "e8_inventory.py"),
                                          "--summary"], cwd=ROOT.parent)
        self.assertEqual(json.loads(output), inventory()["summary"])


if __name__ == "__main__":
    unittest.main()
