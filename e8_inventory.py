"""Read the four historical E8 inventories and emit JSON. No PDF access required."""

import argparse
import ast
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "analysis": "e8-true-kinowlege-analysis/e8_papers_analyzed.json",
    "index": "e8-knowledge/e8_knowledge_index.json",
    "graph": "e8-knowledge/e8_concept_graph.json",
    "extractor": "e8-knowledge/e8_concept_extractor.py",
}

# Identifier lookups documented in RESEARCH-INDEX.md. No local PDF was checked.
PUBLIC_TITLES = {
    "0704.0646": ("Max Tegmark", "The Mathematical Universe"),
    "0704.3091": ("David A. Richter", "Triacontagonal coordinates for the E(8) root system"),
    "0709.3851": ("R. Percacci", "Asymptotic Safety"),
    "0910.1828": ("Jonathan M. Evans", "Trialities and Exceptional Lie Algebras: "
                  "DECONSTRUCTING the Magic Square"),
}


def paper_list(source):
    """Read only the literal PAPERS assignment, never run the legacy extractor."""
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "PAPERS" for t in node.targets
        ):
            return ast.literal_eval(node.value)
    raise ValueError("No literal PAPERS list in the extractor")


def key(name):
    # Remove presentation details for suggestions only. Keep all literal rows.
    name = re.sub(r" \((?:\d{4}|\d+MB)\)(?=\.pdf$|$)", "", name, flags=re.I)
    return "".join(c for c in name.casefold() if c.isalnum())


def inventory(query="", root=ROOT):
    def read(source):
        return (root / SOURCES[source]).read_text(encoding="utf-8")

    analysis, index, graph = (json.loads(read(s)) for s in ("analysis", "index", "graph"))
    records = defaultdict(lambda: defaultdict(list))
    for row in analysis:
        records[row["filename"]]["analysis"].append({
            k: row[k] for k in ("title", "category", "size_mb", "arxiv_id")
        })
    for category, data in index["categories"].items():
        for name in data["papers"]:
            records[name]["index"].append(category)
    for concept, data in graph["concepts"].items():
        for name in data.get("papers", []):
            records[name]["graph"].append(concept)
    for name, label in paper_list(read("extractor")):
        records[name]["extractor"].append(label)

    names = {s: {n for n, by_source in records.items() if s in by_source} for s in SOURCES}
    baseline = names["analysis"]
    candidates = defaultdict(list)
    for name in sorted(baseline):
        candidates[key(name)].append(name)

    needle = query.strip().casefold()

    def matches(value):
        return isinstance(value, str) and needle in value.casefold()

    files = {}
    for name, sources in sorted(records.items()):
        entry = {"sources": dict(sources)}
        if name not in baseline:
            entry["suggested_analysis_names"] = candidates[key(name)]
        match = re.fullmatch(r"(\d{4}\.\d{4})(?:v\d+)?\.pdf", name)
        if match and match[1] in PUBLIC_TITLES:
            author, title = PUBLIC_TITLES[match[1]]
            entry["public_record"] = {"author": author, "title": title,
                                      "url": "https://arxiv.org/abs/" + match[1]}
        fields = [name, *entry.get("public_record", {}).values()]
        for values in sources.values():
            for value in values:
                fields.extend(value.values() if isinstance(value, dict) else [value])
        if any(map(matches, fields)):
            files[name] = entry

    network = graph["knowledge_graph"]
    nodes = sorted(n["id"] for n in network["nodes"])
    edges = network["edges"]
    missing = Counter(e["target"] for e in edges if e["target"] not in nodes)
    summary = {
        "literal_names": len(records),
        "distinct_names_by_source": {s: len(ns) for s, ns in names.items()},
        "exact_matches_in_analysis": {s: len(ns & baseline) for s, ns in names.items()},
        "declared_totals": {"index": index["total_documents"], "graph": graph["total_papers"]},
        "analysis_extensions": dict(Counter(Path(n).suffix for n in baseline)),
        "nodes": len(nodes),
        "edges": len(edges),
        "missing_target_names": len(missing),
        "edges_missing_target": sum(missing.values()),
    }
    selected = [e for e in edges if matches(e["source"]) or matches(e["target"])]
    endpoints = {e[k] for e in selected for k in ("source", "target")}
    return {
        "sources": SOURCES,
        "summary": summary,
        "query": query,
        "files": files,
        "nodes": [n for n in nodes if matches(n) or n in endpoints],
        "edges": selected,
        "missing_targets": {
            target: {"total_edges": count,
                     "suggested_node_ids": [n for n in nodes if key(n) == key(target)]}
            for target, count in sorted(missing.items()) if target in endpoints
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("query", nargs="?", default="", help="Case-insensitive text or filename")
    group.add_argument("--summary", action="store_true", help="Emit global counts only")
    args = parser.parse_args()
    report = inventory(args.query)
    print(json.dumps(report["summary"] if args.summary else report, ensure_ascii=False, indent=2))
