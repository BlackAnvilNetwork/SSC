# SSC Edition 0.5a — machine-checking supplement

Scope: Section 6.1 of SSC Edition 0.5a (Theorems 7–9 and Lemmas B1–B5). This is a partial SMT formal verification and a bounded executable test of the transcript-extraction argument; it is not independent peer review or a kernel-checked proof of the full paper.

## Reproduce

Requires Python 3.10+ and a system Z3 shared library (`libz3`, tested with Z3 4.13.3.0). No Python solver package required.

```sh
python verify_ssc.py
```

Each `smt/*.smt2` file is also a standalone SMT-LIB query, runnable with `z3 file.smt2` when the CLI is installed. The script generates these files and `results.json`. `run.log` is the recorded successful run. The queries assert the negations of the listed properties. UNSAT means no model satisfies the stated assumptions and negated property; SAT is expected for the two negative controls.

## SMT coverage

- B1–B4: local injectivity on the explicitly compared preimages; typed constructors abstract injective serialization and domain separation. Merkle node/leaf, resource cell, chain predecessor/anchor, set and body/event decomposition. No global hash injectivity is assumed.
- B5: event visibility and dependent orientation obligations; a bounded symbolic normalizer checks equality of resource projections iff same event support and same orientations of dependent pairs. It covers all schedules and fixed nonempty footprint assignments for four distinct event labels, two resource keys, two compatible classes and two exclusive modes. The 4-bit signed counters are bounded by 4 and do not overflow. The bounded model checks the orientation characterization, not the unbounded adjacent-swap induction.
- Theorem 9: symbolic shared-compatible-cell diamond over arrays representing sets, with arbitrary existing digest and mode. Other predecessors, effects and receipts are assumed invariant. This is not a proof of application-level commutativity.
- Negative controls: removing exclusive-group separation or requiring only preservation when both events initially enabled admits countermodels.

13 expected UNSAT results and 2 expected SAT controls. An initial integer encoding of the two bounded normalizer queries timed out; the equivalent bounded bit-vector encoding completed with UNSAT for both. Z3 answers are solver-checked results, not externally validated proof certificates.

## Concrete transcript extraction

A separate restricted evaluator implements the domain-separated body, event, group, cell, set, and fixed-depth Merkle root rules of 6.1.1. It uses a canonical typed JSON subset, direct integer resource addresses, unique identity keys and fixed empty effects/receipts. It does not implement production authorization, application execution, recursion or checkpoint migration. It tests all 65 distinct-letter words over 4 events for each of 24 seeded footprint policies (seed 20261207), repeated for full SHA-384 and deliberately truncated 8- and 4-bit test hashes. Each same-root inequivalent pair is checked against the transcript for two explicit distinct inputs with the same digest. The short hashes are test fixtures only, not attacks on SHA-384.

| Digest | Histories | Equivalent-class comparisons | Invariance failures | Inequivalent equal-root pairs | Explicit extracted collisions |
|---|---:|---:|---:|---:|---:|
| 384 | 1560 | 592 | 0 | 0 | 0 |
| 8 | 1560 | 592 | 0 | 161 | 161 |
| 4 | 1560 | 592 | 0 | 4370 | 4370 |

No binding implication failures were observed. No statistical conclusion on full SHA-384 collision security follows from these samples.

## Audit boundary

Theorem 7's general proof relies on induction over arbitrary Merkle depths, group-chain lengths and history lengths. Theorem 8 additionally relies on a polynomial-time extraction algorithm and cryptographic collision resistance. Theorem 9 relies on full deterministic semantic independence, including bidirectional enabledness, not only preservation when both events are initially enabled. The checkpoint and quantum extensions remain deductive arguments, not machine-certified. The 0.5 Python prototype uses a separate truncated key address function and is not identical to the formal 6.1.1 construction. The manuscript correctly qualifies this distinction. No independent human referee or proof assistant kernel has certified the paper.
