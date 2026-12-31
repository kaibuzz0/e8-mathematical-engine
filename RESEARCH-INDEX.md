# E8 research index

The most useful overlooked paper is David Richter’s [*Triacontagonal coordinates for the E(8) root system*](https://arxiv.org/abs/0704.3091). The local catalog files it under general mathematical physics. Its order-30 symmetry gives a concrete test of the 240 roots, independent of the timing experiment.

## Search the historical inventories offline

[e8_inventory.py](e8_inventory.py) reads four files in this checkout and writes JSON to standard output. It parses the old extractor’s literal paper list without executing the extractor. Python 3 is sufficient.

```bash
python3 e8_inventory.py --summary
python3 e8_inventory.py Richter
python3 e8_inventory.py '0704.3091.pdf'
python3 e8_inventory.py 'Gauge Theory'
python3 -m unittest -v test_e8_inventory
```

Omit the query for the complete inventory. Search matches filenames, labels, author and title text, or graph endpoints by case-insensitive substring. Summary counts always cover all sources.

- **101 distinct filename strings** include 99 analyzed names and two unmatched variants. Each row retains its source labels. Normalizing case, punctuation, years and file-size annotations suggests two possible matches. Neither is merged.
- **Graph gaps** appear under `missing_targets`. Suggestions keep the original edges intact. For example, `Gauge Theory` might refer to `GaugeTheory`. E6 has no matching node.
- **Publication records** appear under `public_record` for the four dotted arXiv identifiers checked here. Other historical identifiers and topic labels remain unverified. No document text is searched.

## Reproducible geometry

Checked at [a785980](https://github.com/kaibuzz0/e8-mathematical-engine/tree/a785980757d9b3b2434ed2491ef424300d89c9ba). Run from the repository root with Python 3.

```bash
python3 -m unittest -v test_e8_timing
python3 e8_timing.py
python3 e8_timing.py --mixed
```

- **[Root coordinates](e8_proof_engine.py)** — Seven [tests](test_e8_timing.py) passed across geometry and timing. The reflection closure equals the 112 signed integer and 128 even-parity half-integer roots. The rows labeled simple roots on [older master](https://github.com/kaibuzz0/e8-mathematical-engine/blob/978782b42ee133c8a764d5a7277d634e057a894b/e8_proof_engine.py) were the A8 Cartan matrix, with squared row lengths 5 and 6. The corrected simple roots have squared length 2.
- **[Timing census](e8_timing.py)** — Counts agree with [revision 82](https://github.com/kaibuzz0/the-sound-of-creation/blob/854f928fbebbf41911f12e5c5340209b769c5da9/sounds-to-matter.json) PKT-07 through PKT-09. Unknown integer shifts give 60 classes. Pilot harmonics 5, 6 and 7 give 240, 132 and 240 respectively.
- **Separate follow-up** — Two reflections give 120 opposite pairs by power and 240 distinct complex bispectrum values under ideal circular delays. The [bispectrum literature](https://arxiv.org/abs/1705.00641) explains shift independence. The exact count comes from this catalog. A hardware or noise margin has yet to be established.

### Check the order-30 symmetry

Apply the eight simple reflections in sequence. This permutation splits the roots into **eight cycles of 30**. The [companion geometry package](https://github.com/kaibuzz0/advanced-geometry/tree/a23ae0c4fdd0dd6d2b9c169c761894627f2bfbd9) uses a different simple basis. The cycle counts agree. This check concerns permutations of roots, independent of the physical frequency scale.

```python
from collections import Counter
from e8_proof_engine import E8Structure

def step(x):
    for a in E8Structure.SIMPLE_ROOTS:
        dot = sum(u*v for u, v in zip(x, a))
        x = tuple(u - dot*v for u, v in zip(x, a))
    return x

roots = set(E8Structure.roots())
assert set(map(step, roots)) == roots
cycles = Counter()
while roots:
    start = x = next(iter(roots))
    n = 0
    while x in roots:
        roots.remove(x)
        x = step(x)
        n += 1
    assert x == start
    cycles[n] += 1
assert cycles == {30: 8}
```

## Historical knowledge files

The repository contains filename inventories and generated summaries. No PDF or PostScript source documents were present in the inspected tree. The old scripts expect a separate local collection.

| Historical source | What the files establish |
|---|---|
| [Knowledge index](e8-knowledge/e8_knowledge_index.json) | Reports 98 documents and 177.01 MB. The eight category lists name only 31 entries. |
| [Analyzed filenames](e8-true-kinowlege-analysis/e8_papers_analyzed.json) | 99 unique names across 11 categories. The rounded sizes of 98 PDFs sum to 177.01 MB. Adding `selfdual.ps` at 0.42 MB explains the 177.43 MB total. |
| [Concept graph](e8-knowledge/e8_concept_graph.json) | 10 nodes and 32 directed edges. Only five edges have two declared endpoints. The other 27 point to 22 undeclared target names, including E6, E7 and the spelling `Gauge Theory` versus `GaugeTheory`. |
| [Concept extractor](e8-knowledge/e8_concept_extractor.py) | 95 hard-coded filenames despite the 98-paper comment. Of these, 94 match the 99-name inventory literally. |
| [Deep miner](e8_kinowlege_deep_miner.py) | Filename rules assign topics and infer theorem names. Treat them as search leads. For example, the substring `pin` in “Mapping” triggers the Clifford category for the [F4 geometry paper](https://arxiv.org/abs/0705.3978). |

**Source checks.** The index lists four E8 filenames. The graph substitutes `0701489.pdf` for `0011255.pdf`, while the deep miner labels only `AESToE.pdf` as E8. Keep the three lists separate. The other dotted identifiers resolve to [Tegmark on mathematical reality](https://arxiv.org/abs/0704.0646), [Percacci on asymptotic safety](https://arxiv.org/abs/0709.3851) and [Evans on exceptional Lie algebras](https://arxiv.org/abs/0910.1828). These publication records verify titles. The contents of the original local PDFs remain unverified.
