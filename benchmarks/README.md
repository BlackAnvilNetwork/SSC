# SSC-R comparative performance benchmark — preliminary research report

Environment: AMD EPYC 9V74 80-Core Processor (virtualized host); Python 3.13.5; single-threaded; SHA-384; seed 20261207; median of three runs.

## Scope

These are same-runtime reference models, not production implementations of Aptos Block-STM, Merkle-CRDTs or Merkle Search Trees. The SSC model implements the published resource group rule and reserved identity cells, with a separate binary encoding and incremental batched map update; it is not a bit-for-bit run of the original SSC 0.5a code. The DAG model explicitly hashes predecessor event edges from prior conflicting resource groups and authenticates all event IDs with the same map; it has not been optimized with group nodes or transitive reduction. Chain and Merkle mountain range (MMR) models commit to total order, with replay IDs checked in memory. The MMR retains peaks, not a full proof-serving log. All models apply the same restricted READ/INC/WRITE state transitions and commit to effects and read receipts. No signatures, network, disk, consensus, application-state Merkle roots, recursive proofs or authenticated remote witness validation are timed. Hash call/input-byte counts include framing but exclude one-time map initialization.

The compressed Patricia trie is a proposed alternative commitment format (not the existing SSC wire format), shared by both SSC and DAG. The map uses collision-checked 256-bit positions derived from SHA-384. The flat open-group set hash retains the cost of repeatedly hashing large groups. Timings may vary on a shared VM.

## Fixed-depth map (256 levels)

| Workload | Events | Root interval | Chain events/s | MMR events/s | SSC events/s | DAG events/s |
|---|---:|---:|---:|---:|---:|---:|
| wide mixed | 600 | 60 | 183,662 | 160,786 | 518 | 1,593 |
| contended mixed | 600 | 60 | 169,265 | 170,080 | 948 | 1,733 |
| hot commuting | 600 | 60 | 214,807 | 192,323 | 1,593 | 1,606 |
| hot phase change | 600 | 60 | 221,898 | 205,594 | 1,689 | 1,719 |
| wide per-event | 160 | 1 | 174,273 | 113,339 | 561 | 1,681 |
| hot per-event | 160 | 1 | 206,781 | 128,688 | 783 | 1,655 |

## Compressed map (alternative format)

| Workload | Events | Root interval | SSC events/s | DAG events/s | SSC hash bytes/event | DAG hash bytes/event |
|---|---:|---:|---:|---:|---:|---:|
| wide mixed | 600 | 60 | 10,195 | 35,888 | 5,111 | 1,358 |
| contended mixed | 600 | 60 | 18,012 | 35,789 | 2,819 | 1,473 |
| hot commuting | 600 | 60 | 28,666 | 38,029 | 1,953 | 1,313 |
| wide per-event | 600 | 1 | 9,544 | 32,463 | 5,162 | 1,358 |
| hot per-event | 600 | 1 | 7,523 | 33,549 | 18,485 | 1,313 |
| large phase change | 1200 | 60 | 27,479 | 9,795 | 2,112 | 17,044 |
| large phase change | 3600 | 60 | 21,248 | 3,104 | 2,842 | 48,448 |

Large phase change = first half pure increments on one key, second half reads of that key. A naive explicit-edge dependency representation has (n/2)^2 edges. SSC commits to the previous group via one group digest. This is a workload-specific comparison, not a lower bound on all DAG implementations.

## Merge, 256 events per branch

Branches start at an empty base, are already materialized and trusted as valid, with precomputed complete mode summaries. In both map variants the left map is cloned before timing; chain/MMR clone the left engine before timing and replay the right branch. SSC and DAG merge materialized data then recompute the affected root. No proof checking or networking is timed. State, receipts, root and one exclusive-write continuation are checked against serial execution. Conflicting branches are rejected (no rebase benchmark).

| Map | Scenario | Chain ms | MMR ms | SSC ms | DAG ms |
|---|---|---:|---:|---:|---:|
| Fixed | disjoint | 1.175 | 1.369 | 205.818 | 161.284 |
| Fixed | shared INC | 1.189 | 3.257 | 208.805 | 163.580 |
| Fixed | conflict | 0.003 | 0.004 | 0.008 | 0.007 |
| Compressed | disjoint | 1.232 | 1.589 | 10.065 | 6.055 |
| Compressed | shared INC | 1.158 | 1.285 | 9.464 | 6.280 |
| Compressed | conflict | 0.003 | 0.003 | 0.003 | 0.003 |

## Interpretation

SSC does not beat conventional total-order logs on raw update cost and generally loses to the explicit-edge DAG on mixed workloads. Compressed maps substantially improve both trajectory representations. SSC has a clear advantage over the tested explicit-edge DAG when many commuting events are followed by another large group; a group-node DAG could also avoid edge expansion and remains an untested baseline. The per-event hot-key workload reveals the flat group-set hashing bottleneck. Permanent event identities prevent resource-map storage from being bounded independently of history.

## Reproduce

```sh
python benchmark.py > results.json
python optimized.py > optimized_results.json
```

External comparisons (not measured here):
- Gelashvili et al., Block-STM (PPoPP 2023), https://arxiv.org/abs/2203.06871 — parallel execution, up to 170k TPS in Aptos benchmark with 32 threads.
- Sanjuan et al., Merkle-CRDTs, https://arxiv.org/abs/2004.00107 — Merkle DAG replication/causality.
- Auvolat and Taïani, Merkle Search Trees (SRDS 2019), https://dcreager.net/papers/Auvolat2019/ — authenticated state synchronization.

Next steps: optimized group-node DAG, actual Merkle Search Tree library, authenticated diff/merge with witness verification, persistent incremental group trees, Rust implementation, end-to-end comparable proof-enabled workloads.
