# E8 Mathematical Engine v2.0

**Complete Mathematical Discovery System**

Honoring the exceptional Lie group E8 (248 dimensions) - the most symmetric structure in mathematics.

[Research index](RESEARCH-INDEX.md) · [Offline bibliography reconciliation](e8_inventory.py) · [Timing census](e8_timing.py)

## Overview

This unified repository combines three mathematical tools:

1. **E8 Proof Engine** - Mathematical conjecture analysis and verification
2. **Prime Discovery Suite** - Search for unknown primes using E8 structure  
3. **E8 Knowledge Index** - 98 mathematical physics papers on exceptional groups

## Repository Structure

```
e8-mathematical-engine/
├──
│   # Core E8 Mathematical Proof Engine
├── e8_proof_engine.py              # Main proof engine
├── README.md                       # This file
│
├── prime-discovery/                # Prime Discovery Suite
│   ├── prime_discovery.py          # Find unknown primes
│   ├── prime_finder.py             # Next prime finder
│   └── README.md                   # Prime docs
│
└── e8-knowledge/                   # E8 Knowledge Base
    ├── e8_knowledge_miner.py       # Index 98 papers
    ├── e8_concept_extractor.py     # Extract concepts
    ├── e8_knowledge_index.json     # Paper index
    └── e8_concept_graph.json       # Knowledge graph
```

## Quick Start

```bash
# 1. E8 Proof Engine - Analyze mathematical conjectures
python3 e8_proof_engine.py

# 2. Prime Discovery - Find unknown primes
python3 prime-discovery/prime_discovery.py --discover

# 3. Knowledge Index - Search 98 mathematical papers
python3 e8-knowledge/e8_knowledge_miner.py
```

## What This System Does

### 🔬 E8 Proof Engine
- Verifies Goldbach's conjecture up to N
- Analyzes primes using E8 lattice structure
- Suggests proof strategies using exceptional symmetry
- Database of 5 unsolved conjectures

### 🔢 Prime Discovery Suite
- **Next Prime Mode:** Find primes after any number
- **Discovery Mode:** Search for genuinely unknown primes (100+ digits)
- Generates primality certificates with SHA256 verification
- Continuous discovery mode for long-running searches

### 📚 E8 Knowledge Base
- Indexed 98 mathematical physics papers
- Categories: E8 Theory, Lie Groups, Gauge Theory, Supersymmetry
- Knowledge graph with 10 concepts and 32 relationships
- 177 MB of exceptional mathematics

## E8 Mathematical Structure

- **Rank:** 8
- **Dimension:** 248  
- **Weyl Group Order:** 696,729,600
- **Root System:** 240 roots
- **Significance:** Largest exceptional Lie group

### Why the same packet can represent four roots

The [Sounds to Matter experiment, revision 82](https://github.com/kaibuzz0/the-sound-of-creation/blob/854f928fbebbf41911f12e5c5340209b769c5da9/sounds-to-matter.json)
uses each E8 root as four consecutive cosine/sine coefficient pairs at
108, 216, 324 and 432 Hz. The first sample matters. A right shift by four
of the 16 samples makes 236 roots look exactly like different roots.

Run the census and its independent tests with the Python standard library.

```bash
python3 e8_timing.py
python3 -m unittest -v test_e8_timing
# Optional comparison with a local copy of the research archive
python3 e8_timing.py --archive /path/to/sounds-to-matter.json
```

`E8Structure.SIMPLE_ROOTS` now contains Euclidean E8 simple roots. The
previous rows formed the A8 Cartan matrix. `E8Structure.roots()` builds
all 240 vectors by reflection in the eight simple roots. Its lexicographic
order differs from the archive, so compare coordinates instead of row numbers.
Tests also construct the 112 signed two-entry roots and 128 half-integral
roots with an even number of minus signs directly.

For a right shift by **s** samples, pair **k** rotates by **ks/16** turns.
At each nonzero pair radius the four possible points form a square. A
shift can land back in the catalog only if every occupied pair rotates
by a multiple of a quarter turn. This also suffices. Signed integer
coordinates stay in the catalog. For half-integral roots all four pairs
are occupied, so **s** is a multiple of four. Each quarter turn flips
one sign and swaps two coordinates. The total number of quarter turns is
`(1 + 2 + 3 + 4) × s/4`, always even, preserving sign parity.

| Occupied harmonics | Roots | First positive shift to any root | First return to the same root |
|---|---:|---:|---:|
| Includes 1 or 3 | 216 | 4 | 16 |
| Only even, includes 2 | 20 | 2 | 8 |
| Only 4 | 4 | 1 | 4 |

The ratio of the last two columns is four in every row. Even the four
roots fixed by a four-sample delay cycle through four labels under
one-sample delays. This gives 60 classes of four.

A separate, phase-locked pilot at harmonic **k** restricts shifts to
`ks = 0 mod 16`. Harmonics 5 and 7 each allow only shift zero within
the packet. Harmonic 6 also allows shift eight, leaving 24 singletons
and 108 pairs. The script computes these counts by rotating coefficients
without trigonometric rounding. Its JSON shift rows give the shift,
total matches, unchanged labels and changed labels in that order.
The optional archive check compares the signed root catalog and the
reported counts in PKT-07 through PKT-09. These conclusions assume
noiseless, integer circular shifts over one cycle.

### Follow-up experiment · separate all 240 labels without a timing pilot

Run `python3 e8_timing.py --mixed` to check a new design beyond revision 82.
Before assigning the four cosine/sine pairs, transform each row vector
by `X H(U) H(W)`, with Householder reflections `H(v) = I − 2vvᵀ/(vᵀv)`.

- `U = (2, −3, −1, −2, −5, 1, 2, 4)`
- `W = (−2, −6, −3, 5, 3, −4, 2, −5)`

Starting from doubled coordinates, the program applies `32 H(U)` and
`64 H(W)` using integer operations. The resulting coefficients have
common denominator 4096. For complex pairs `zₖ = cosineₖ + i sineₖ`,
the four squared magnitudes give 120 distinct patterns. Each pattern
belongs to exactly two opposite vectors. Both of their first two
harmonics are nonzero. A delay of angle θ would have to multiply these
harmonics by `exp(iθ) = −1` and `exp(2iθ) = −1` to turn one into the
other. Squaring the first multiplier gives +1, so no such delay exists.

There is also a direct way to identify the label. The complex bispectrum
`z₁² × conjugate(z₂)` cancels both phase factors for any common delay.
Its integer numerator takes **240 distinct values**, even using only
the first two harmonics. The imaginary parts alone are distinct, though
their smallest gap is just `2035712 / 2³⁶ ≈ 0.00002962`.
This proves separation for this finite catalog
under ideal circular delays, including fractional samples. It assumes
known gain and polarity. Noise, filtering and clock drift can change the
measured values. This check gives no error rate for those conditions.

## Mathematical Conjectures Supported

1. **Goldbach's Conjecture** - Every even integer > 2 is sum of two primes
2. **Twin Prime Conjecture** - Infinitely many twin primes
3. **Riemann Hypothesis** - Zeros on critical line Re(s)=1/2
4. **Collatz Conjecture** - All sequences reach 1
5. **abc Conjecture** - Quality bound on abc triples

## Prime Discovery Modes

```bash
# Find next prime after a number
python3 prime-discovery/prime_discovery.py --next 100

# Search for unknown primes
python3 prime-discovery/prime_discovery.py --gap 200

# Continuous discovery
python3 prime-discovery/prime_discovery.py --discover
```

## Knowledge Base Categories

- **E8 Theory** (4 papers) - 248-dimensional exceptional structure
- **Lie Groups** - Representations, F4, G2, E6, E7
- **Gauge Theory** (5 papers) - BRST quantization
- **Clifford Algebra** (5 papers) - Geometric algebra
- **Supersymmetry** (5 papers) - Supergravity, superstrings
- **Grand Unification** (3 papers) - Force unification
- **Cohomology** (4 papers) - Algebraic topology
- **String Theory** (4 papers) - Compactification

## Installation

```bash
git clone https://github.com/kaibuzz0/e8-mathematical-engine.git
cd e8-mathematical-engine

# Optional: Install sympy for deterministic prime checking
pip install sympy
```

## Usage Examples

### Verify Goldbach's Conjecture
```bash
python3 e8_proof_engine.py
# Select [1] Verify Goldbach
# Enter limit: 1000
```

### Discover Unknown Primes
```bash
python3 prime-discovery/prime_discovery.py --discover
# Searches for 100-500 digit primes
# Saves discoveries with certificates
```

### Search Knowledge Base
```bash
python3 e8-knowledge/e8_knowledge_miner.py
# Commands: list, search, e8, quit
```

## Mathematical Significance

E8 is the most symmetric object in mathematics:
- **String Theory:** E8×E8 heterotic string
- **M-Theory:** Appears in compactification
- **Grand Unification:** E8 contains all gauge groups
- **Exceptional Jordan Algebras:** Related structures
- **Garrett Lisi's Theory:** E8 as Theory of Everything

## Papers Indexed (98 Total)

Key papers include:
- Doran & Lasenby: Geometric Algebra for Physicists (600 pages)
- Baulieu: BRST Methods
- Martin: Supersymmetry Primer
- PDG: Review of Particle Physics (73 MB)
- Multiple arXiv papers on E8, F4, G2 exceptional groups

## License

Open source for mathematical research and education.

---

**E8 Mathematical Engine v2.0**

*Honoring the exceptional Lie group E8*
*The most symmetric structure in mathematics*

**Unified Repository:** Prime Discovery + Proof Engine + Knowledge Base
