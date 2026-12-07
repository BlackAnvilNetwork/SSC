# Super State Curves (SSC)

**Algebraic Limits of Cryptographically Composable Histories — Edition 0.5a**

SSC is an independent mathematical and cryptographic research program investigating authenticated commitments to partially commutative computational histories. Independent event reorderings should preserve a trajectory commitment; inequivalent histories should be computationally difficult to commit to the same root.

## Research materials

- [Edition 0.5a whitepaper (complete Markdown manuscript)](paper/SSC_Edition_0.5a.md). The original PDF is pending upload.
- [Formal trajectory-binding and trace-invariance proof](paper/BINDING_PROOF.md): Theorems 7–9, supporting lemmas, constructive collision extraction, checkpoint conditions and the conditional quantum reduction.
- [Machine-checking supplement](verification/README.md): Z3 obligations, executable verifier, generated SMT-LIB queries, results and execution log.
- [Edition 0.5 reference experiments](experiments/ssc05_tests.py) · [Recorded results](experiments/results.json)

## Central result

Under the specified encoding, footprint, genesis and authenticated-data-structure assumptions, an efficient adversary finding inequivalent SSC-R histories with the same trajectory root can be converted into an efficient hash-collision adversary, with no loss in success probability and polynomial extraction overhead. Equivalent histories produce identical roots under the strong semantic independence conditions. The paper also establishes exact capacity bounds for restricted composable history models and a graph-dependent capacity formula.

## Verification status

The published manuscript is preserved unchanged. The subsequent supplement reports 13/13 UNSAT obligations, 2/2 expected SAT negative controls and 4,531/4,531 explicit collision extractions from deliberately shortened hash fixtures. These constitute partial machine checking and bounded experiments, not complete unbounded proof-assistant verification, independent academic peer review or a production-security guarantee. Full SHA-384 security is assumed, not proven by these experiments. The manuscript and supplement distinguish resource-address collision assumptions and prototype limitations.

## Reproduce

Run from the repository root with Python 3.10+:

```sh
cd verification
python verify_ssc.py
cd ../experiments
python ssc05_tests.py
```

The machine-checking script requires a system Z3 shared library (`libz3`, tested with 4.13.3.0). See the [supplement](verification/README.md) for exact coverage and instructions. The original reference experiments use the Python standard library.

## Research status

Research draft. Open problems include unbounded proof-assistant formalization, independent review, performance evaluation and implementation of proof-assisted evolution. No claim of established scientific priority or complete-system post-quantum security is made. SSC is separate from TP-QSL and is not a production protocol.

## License

See the repository's existing [MIT license](LICENSE).
