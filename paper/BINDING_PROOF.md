# SSC-R — formal trajectory binding and trace invariance

Extract from *Super State Curves*, Edition 0.5a, §6.1.1–6.1.8. For context, definitions and references, see the [full manuscript](SSC_Edition_0.5a.md). The subsequent [verification supplement](../verification/README.md) reports partial SMT checking, not a kernel-checked proof or peer review.

## 6.1.1 Formal commitment conventions

The following conventions make the security reduction explicit. Let $H=H_{\lambda,s}$ be a publicly evaluable hash family with output length $\lambda$ and public parameters $s$. For a role tag $t$, write $H_t(z_1,\ldots,z_r)=H(\operatorname{Enc}(t,z_1,\ldots,z_r))$, where the typed tuple encoding is injective, including arity, lengths, key ordering and mode/class identifiers. The public context $C$ is fixed for the security experiment. The hash inputs used below are evaluated with the same parameters. The reference specification uses these domains:

$$b_e=H_{\mathrm{BODY}}(C,e),\qquad g_k=H_{\mathrm{GENESIS}}(C,k).$$

The canonical body $e$ includes the event identifier, authority domain, payload, fixed footprint and all other consensus-relevant signed fields. It need not include incidental signature randomness. Authorization is verified separately. For a finite set $S$ of event digests, one sufficient set commitment is

$$s_k(S)=H_{\mathrm{SET}}(C,k,|S|,\operatorname{Sort}(S)).$$

A canonical Merkle set with a corresponding collision-extraction argument can replace this flat hash. For a nonempty group, define

$$c'=H_{\mathrm{GROUP}}(C,k,c,m,s_k(S)).$$

Closing an empty group is the identity on $c$; the only empty cell in a genesis-based resource history is $(g_k,\bot,\varnothing)$. An event takes one predecessor digest for each key: the existing $c$ when joining, or $c'$ when opening. Its sorted predecessor vector includes the keys themselves. Its authenticated hash is

$$h_e=H_{\mathrm{EVENT}}(C,b_e,\operatorname{Pred}(e),\operatorname{Effect}(e),\operatorname{Receipt}(e)).$$

The event hash is inserted in every touched cell. The cell commitment is

$$L_k=H_{\mathrm{CELL}}(C,k,c_k,m_k,s_k(S_k)).$$

Use a canonical binary sparse Merkle map of fixed depth $L$. Initially assume an injective fixed-width encoding $\iota:K\to\{0,1\}^L$. A present leaf binds its key and value $L_k$; an absent leaf has a separate tag. Each internal node binds its ordered child digests with a distinct node tag. The context, tree role and any depth/position fields required by the chosen canonical encoding are fixed or explicitly committed. Default empty subtree hashes are computed by the same canonical recursion, not supplied as unauthenticated constants. Only populated cells appear in the map; touched trajectory cells are never deleted within the proof domain. Write $R_C(P)$ for the resulting trajectory root after deterministic evaluation of a finite admissible distinct-letter history $P$ from canonical genesis. The evaluation transcript includes all hash input/output pairs, including defaults, genesis anchors and any cached computations on which the evaluated root depends.

For this theorem every event has a nonempty committed footprint; all resource history groups are nonempty, maximal runs of a single self-compatible mode or exclusive singletons. Event IDs are unique within a history. The dependence relation compares the fixed event bodies and is exactly the resource conflict relation of Section 2. If additional dependencies are required, they must be included in the footprint policy. These are structural requirements; authorization, enabledness and actual effects are checked by execution or proof separately.

## 6.1.2 Binding lemmas

**Lemma B1 (collision-free transcript injectivity).** Let $\mathcal U$ be the finite set of encoded hash inputs evaluated in the combined transcripts of two histories. If there are no distinct $u,v\in\mathcal U$ with $H(u)=H(v)$, then $H|_{\mathcal U}$ is injective. In particular, equality of two evaluated digests implies equality of their input encodings, hence equality of the domain tags and all fields.

*Proof.* The negation of injectivity on $\mathcal U$ is exactly a collision on that set. Injectivity of the tuple encoding then gives field equality. This does not assume that $H$ is injective on its full domain. $\square$

**Lemma B2 (canonical Merkle map binding).** For two finite resource maps constructed under the same parameters, root equality and absence of a collision in the combined construction transcript imply equality of the maps.

*Proof.* Descend from the equal roots. At an internal node, Lemma B1 implies equality of the ordered left and right child digests. At a leaf, it implies identical presence tags and, if present, identical key and value. Induction on the remaining depth proves equality of the maps. Canonical default subtree digests are included in the transcript, so an absent subtree can be compared with a populated one by the same argument. In a sparse implementation one need not expand all empty branches: their canonical contents are already known. $\square$

**Lemma B3 (closed-chain and open-group binding).** Let $G_k(P)=((m_1,S_1),\ldots,(m_r,S_r))$ be the normalized resource projection of $P$, with event digests as members. For $r>0$, its closed chain is $c_0=g_k$ and

$$c_i=H_{\mathrm{GROUP}}(C,k,c_{i-1},m_i,s_k(S_i)),\quad 1\le i<r,$$

and its final cell is $(c_{r-1},m_r,S_r)$. The empty projection has its canonical empty cell. If two final cell commitments for $k$ agree without a transcript collision, their entire normalized resource projections agree.

*Proof.* Lemma B1 applied to the cell digest gives equal closed digests, modes and set roots. Applied to the set roots, it gives equal sorted member lists and hence equal open groups. If one cell is empty, both must be empty. Otherwise compare the two closed chains backwards. Whenever both terminal closed digests are group hashes, Lemma B1 implies equality of the previous digests, modes and set roots; another application to the set roots gives equality of the corresponding member sets. Continue until an anchor is reached. If one chain ends before the other, equality would identify a GENESIS input with a GROUP input, which are distinct by domain separation. That is a collision. Thus both chains terminate simultaneously, with equal lengths and identical groups at every index. $\square$

**Lemma B4 (event-body binding).** If $h_e=h_f$ in the combined transcript without a collision, then $e=f$ as canonical bodies, and the predecessor vectors, normalized effects and receipts committed by those hashes also agree.

*Proof.* Apply Lemma B1 to the EVENT inputs, obtaining field equality including $b_e=b_f$. Apply Lemma B1 to the BODY inputs, obtaining equality of canonical bodies. In particular two different identities cannot be collapsed by the open-group set representation in a collision-free transcript. $\square$

**Lemma B5 (resource projections determine traces).** For distinct-letter histories with nonempty fixed footprints and the stated mode policy, equality of normalized resource projections in canonical event bodies implies trace equivalence.

*Proof.* Every event occurs in at least one resource projection; equality of all projections therefore gives equality of the event sets. Each dependent pair $e,f$ conflicts at some shared key. Its members must lie in distinct ordered groups at that key, so the projections determine their relative order. Thus the two histories agree on the orientation of every dependent pair.

Induct on the common length. The empty case is immediate. Write $P=eP'$ and $Q=UeV$. Every member $f$ of $U$ is before $e$ in $Q$ and after $e$ in $P$. If $f$ were dependent on $e$, this would contradict equality of dependent-pair orientations. Hence $e$ can be moved left across all of $U$ by adjacent independent swaps, giving $Q\equiv eUV$. The suffixes $P'$ and $UV$ have equal event sets and agree on every remaining dependent pair. By induction they are equivalent, and so $P\equiv Q$. $\square$

This is the relevant classical trace projection characterization [2--4], applied to resource-normalized groups. No new algebraic hardness assumption is involved.

## 6.1.3 Theorem 7 (SSC-B1): structural trajectory binding

**Theorem.** Let $P,Q$ be two finite admissible distinct-letter histories evaluated deterministically from the same canonical genesis and context using Section 6.1.1. If $R_C(P)=R_C(Q)$, either $P\equiv Q$ or the combined evaluation transcript contains distinct inputs $u,v$ with $H(u)=H(v)$.

*Proof.* Assume equal roots and no transcript collision. By Lemma B2 the resource maps agree. Thus all populated keys and cell commitments agree; all absent keys have empty projections. Lemma B3 gives identical normalized group histories on every key. Lemma B4 lets us replace their event hashes with the unique corresponding canonical event bodies, without losing any member. This yields equality of all exact resource projections. Lemma B5 implies $P\equiv Q$. Taking the contrapositive under root equality proves the claim. $\square$

$$\boxed{R_C(P)=R_C(Q)\ \land\ P\not\equiv Q\quad\Longrightarrow\quad \exists u\ne v:\ H(u)=H(v).}$$

The implication is deterministic and concerns the actual computation transcript. It is not a global injectivity claim for a finite digest, nor does it require an efficient historical opening interface. The reduction below obtains all required preimages by recomputing the two adversarially supplied histories from genesis, not by inverting their final roots.

## 6.1.4 Theorem 8 (SSC-B2): collision-resistance reduction

Define a binding experiment: sample the public hash parameters, fix or canonically generate the context/genesis, and give the parameters to an adversary $\mathcal A$. It outputs explicit classical histories $P,Q$. Success requires admissibility, $P\not\equiv Q$ and $R_C(P)=R_C(Q)$. Assume that these histories, their encodings and their deterministic evaluation transcripts are polynomially bounded in the security parameter. Denote success probability by $\operatorname{Adv}^{\mathrm{Bind}}_{\mathrm{SSC},\mathcal A}(\lambda)$. The corresponding hash collision experiment requires distinct explicit strings with equal hash output; write its success probability as $\operatorname{Adv}^{\mathrm{CR}}_{H,\mathcal B}(\lambda)$.

**Theorem.** For each polynomial-time binding adversary $\mathcal A$ there is a polynomial-time collision adversary $\mathcal B^{\mathcal A}$ with

$$\boxed{\operatorname{Adv}^{\mathrm{Bind}}_{\mathrm{SSC},\mathcal A}(\lambda)\le\operatorname{Adv}^{\mathrm{CR}}_{H,\mathcal B}(\lambda).}$$

*Proof.* Run $\mathcal A$ once. Evaluate both output histories from canonical genesis, recording every encoded hash input under its digest in a dictionary. On a repeated digest, compare the stored input and the new input. If different, immediately return the two strings as a collision. Otherwise continue. If evaluation completes without finding a collision, return failure. Malformed inputs may be rejected. Theorem 7 guarantees that every successful binding attack supplies a transcript in which the dictionary procedure finds a collision. The reduction can also succeed on outputs that do not win the binding game; therefore its success probability is at least that of $\mathcal A$. No guessing of the collision location or rewinding is needed. $\square$

```text
Extract(A, parameters, context):
    P, Q = A(parameters, context)
    T = empty dictionary
    Evaluate both histories from genesis using:
        RecordedHash(input):
            d = H(input)
            if d in T and T[d] != input:
                terminate with collision (T[d], input)
            T[d] = input
            return d
    return failure
```

Let $T_A$ be adversarial runtime, $T_E$ evaluation runtime, $q_H$ the total number of hash evaluations, and $B$ the total encoded input length in the transcript. A balanced dictionary keyed by digests uses $O(q_H\log q_H)$ key comparisons, in addition to evaluation and copying/comparing input strings; with bit-cost accounting an upper bound is $T_A+T_E+O(B+q_H\lambda\log(q_H+1))$. Transcript storage is $O(B+q_H\lambda)$ bits, plus polynomial data-structure overhead. These bounds assume the dictionary stores or references one copy of each input and compares repeated inputs linearly in their lengths. There is no multiplicative success-probability loss. The overhead is not a production cost claim: it belongs to the reduction.

**Corollary.** Under collision resistance of $H$, the binding advantage of any polynomial-time adversary in the stated game is negligible. If distinct commitment layers instead use different primitives, the reduction outputs a collision or binding violation in one of those layers, and their advantages must be included separately.

## 6.1.5 Theorem 9 (SSC-I1): trace invariance

**Theorem.** Under deterministic execution and the strong semantic diamond property of Section 2.2, including unchanged normalized effects and event-indexed receipts, $P\equiv Q$ implies $R_C(P)=R_C(Q)$ for valid histories from the same base.

*Proof.* It suffices to exchange adjacent independent events $e,f$ after a common prefix $U$. At a key used by only one of the events, the other cannot alter its predecessor inputs. At every shared key the modes are identical and self-compatible. If the existing open group has that mode, both events join and use the same closed digest. Otherwise the first closes the old group and opens a new one, and the second joins; in either ordering both take the digest of the closed base group. Thus every event has the same predecessor vector in both executions. Its body is fixed and its normalized effects and receipts agree by the diamond hypothesis. The EVENT hashes therefore agree event by event. The resulting open groups are identical sets, the remaining cells agree, and the application/replay state and event-indexed observations agree by the semantic hypothesis. Both orders are admissible: moving an independent event left preserves enabledness, including across the other event. A deterministic common suffix therefore has the same result. Iterate over the finite sequence of adjacent swaps defining trace equivalence. $\square$

Binding and invariance have distinct hypotheses. Binding requires structurally well-formed histories and collision resistance; semantic independence is additionally necessary for invariance of execution-dependent hashes and validity of reordered histories. Under these assumptions SSC-R commits computationally to trace equivalence classes: equivalent valid histories agree exactly, and efficient adversaries cannot find inequivalent histories that agree except by violating the commitment assumptions. This does not imply that a verifier holding only a root can decide equivalence, recover events or validate execution.

## 6.1.6 Checkpoint extension

Let $B$ be an admissible common prefix and $P,Q$ extensions whose event IDs do not repeat identifiers in $B$. Under the genesis-based theorem, equality $R_C(BP)=R_C(BQ)$ implies either a transcript collision or $BP\equiv BQ$. In the latter case both extensions contain the same events and preserve all relative orders of dependent extension pairs, because the common prefix can be removed from the event sets and pair orientations. Lemma B5 gives $P\equiv Q$. Hence the binding reduction applies to suffixes of a common prefix when the full prefix transcript is available or reproducible by the reduction with polynomial overhead.

An opaque checkpoint digest alone is not a known hash preimage. If it is treated as a chain anchor, equality with a freshly computed GROUP digest does not automatically yield an explicit collision unless the anchor preimage is known. One cannot invoke the transcript extraction argument across arbitrary pruned checkpoints without additional justification. Two explicit profiles are therefore distinguished:

- **History-preserving:** retain or make available sufficient authenticated construction data to reproduce the necessary base transcript. The proof continues to bind the full history, with the same reduction subject to polynomial evaluability.
- **Fresh epoch:** verify an authoritative checkpoint, bind its previous roots, policy and new epoch identifier into a new context, and initialize a new trajectory map with domain-separated genesis anchors. For example, $g_{k,j}=H_{\mathrm{CHECKPOINT}}(C,j,k,R_{\mathrm{prev}},V_k)$, where $V_k$ is an authenticated carried-forward value commitment, including canonical absence. The canonical new map and anchor derivation must be reproducible; any pre-existing application and replay state is authenticated separately. Start each new resource trajectory with an empty group at its new anchor. The proof then applies within that epoch. The prior root is a historical anchor, not a claim that pruned event bodies can be opened.

Neither profile independently supplies checkpoint finality, historical availability or cross-epoch business-operation uniqueness. Pruned prior roots cannot establish those properties without a separate protocol and evidence.

## 6.1.7 Quantum adversaries and resource addresses

The collision reduction is straight-line: run the adversary once, receive its classical output histories, and evaluate them with public parameters. If $H$ is collision-resistant against quantum polynomial-time adversaries, and the histories have polynomial-size classical descriptions and evaluation transcripts, the same extraction algorithm yields

$$\operatorname{Adv}^{\mathrm{QBind}}_{\mathrm{SSC},\mathcal A}\le\operatorname{Adv}^{\mathrm{QCR}}_{H,\mathcal B}.$$

This is conditional quantum trajectory binding, not a proof of the quantum security of signatures, proof systems or the complete protocol. No random-oracle programming or quantum rewinding is used.

For the main theorem the resource-address encoding was injective. The Edition 0.5 Python reference instead computes sparse-map positions as the first 256 bits of a SHA-384 digest. A collision in that truncated address function $K_H$ is not necessarily a collision in the full hash. The implementation asserts no duplicate mapped positions within a map; that check alone does not justify ignoring cross-history address collisions in a general reduction. A conservative extension records all resource-address evaluations and either extracts a distinct-key address collision or applies the injective-on-transcript Merkle argument. For the hash-derived address profile this gives, with suitable efficient reductions,

$$\operatorname{Adv}^{\mathrm{Bind}}_{\mathrm{SSC}}\le\operatorname{Adv}^{\mathrm{CR}}_H+\operatorname{Adv}^{\mathrm{CR}}_{K_H}.$$

A production profile should specify injective fixed-width resource identifiers, full-width address hashing with its own collision assumption, or an authenticated collision-resolution scheme with a binding proof. The 256-bit address derivation in the reference is not a basis for claiming an exclusively 384-bit collision-security profile. The reference code and original experimental results are unchanged in this revision.

## 6.1.8 Security boundary

| Property | Status under the stated assumptions |
|:--|:--|
| Canonical event and resource-history binding | Reduced to hash collision resistance |
| Dependent ordering and trace-class binding | Theorems 7 and 8 |
| Independent-order invariance | Theorem 9, under semantic diamond conditions |
| Quantum trajectory binding | Conditional on quantum collision resistance |
| Replay enforcement | Separate valid-transition requirement |
| Authorization and truthful execution | Separate execution or proof relation |
| Historical openings and availability | Require retained data or witnesses |
| Distributed agreement and finality | Not provided by the commitment |
| Recursive argument soundness | Separate proof-system assumption |
| Root-only arbitrary composition | Not established; capacity limits remain |

These are deductive proofs, not machine-checked formalizations or independent cryptanalysis. The theorem is for the specified canonical construction, not a certification that every optimization or the experimental Python serialization implements the exact same protocol. The proof establishes binding when comparing explicit valid histories; it does not turn an unauthenticated root into evidence of a valid history. C0 and SSC-P must enforce execution and proof obligations separately.


