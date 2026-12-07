---
title: "Super State Curves"
subtitle: "Algebraic Limits of Cryptographically Composable Histories"
date: "Edition 0.5a • December 7, 2026"
lang: en
geometry: margin=0.92in
fontsize: 11pt
colorlinks: true
linkcolor: NavyBlue
urlcolor: NavyBlue
header-includes:
  - \usepackage{amsmath,amssymb,booktabs,microtype}
  - \usepackage{fancyhdr}
  - \pagestyle{fancy}
  - \fancyhf{}
  - \fancyhead[L]{\small SSC RESEARCH / EDITION 0.5a}
  - \fancyhead[R]{\small RESEARCH DRAFT}
  - \fancyfoot[R]{\thepage}
  - \setlength{\headheight}{14pt}
  - \setlength{\emergencystretch}{3em}
---

**Status:** Mathematical research draft; formal trajectory-binding reduction; retained Edition 0.5 reference experiments. Not peer reviewed or machine-verified. No production security or priority claim.

# Abstract

Super State Curves (SSC) investigate cryptographic commitments to concurrent computational histories. The intended equivalence relation erases irrelevant ordering between independent events while preserving the order of dependent events. Edition 0.5 develops this objective into a finite-algebra extremal problem and a witness-assisted authenticated execution architecture.

For a family of $m$ mutually independent conflicting pairs, we establish exact minimum target cardinalities for three separation requirements: contextual single-swap separation, order binding, and full distinct-letter injectivity. Finite monoids require respectively $3^m$, $3^m$ and $5^m$ elements. Finite groups require $\min(6^m,2\cdot4^m)$, $6^m$ and $6^m$. These are capacity results, not claims of cryptographic hardness. A deterministic root-only partial composition interface that exactly rejects replay requires $2^n$ representations for an unrestricted subset family of $n$ events. Combining replay and order separation yields a stronger graph-dependent exact capacity: the sum of the numbers of acyclic orientations of every induced subgraph of the dependency graph. This connects SSC to classical trace theory, graph orientation enumeration, and set-disjointness lower bounds.

Edition 0.5a adds a formal collision-extraction reduction for SSC-R: equal roots of inequivalent admissible histories imply an explicit collision in the evaluation transcript. It also formalizes trace invariance, qualifies the checkpoint model and establishes conditional quantum trajectory binding.

We retain the resource-indexed hash frontier (SSC-R), reject second-order signatures and small matrix products as security shortcuts, and specify a conservative witness-assisted baseline (C0). The Edition 0.5 executable experiments check 1,100 dependency graphs, 3,905 restricted traces across five family sizes, 2,736 independent event swaps, 1,000 branch pairs, and 200 complete sparse-Merkle diff proofs. A separate toy attack reproduces equal-displacement signature collisions in 60/60 trials. The prototype does not implement recursive proofs or authorization. Its results establish functional consistency in a restricted model, not security or scalability in production.

# 1. Scope and contribution

SSC is independent of any particular blockchain, game, or settlement network. The research question is whether histories can be committed, compared and composed without preserving irrelevant execution order, and what information must remain available to do so safely.

Edition 0.4 distinguished SWAP, OB and INJ; proposed the $6^m$ order-binding group result; and reported attacks against the two algebraic candidates C1 and C2 [1]. Edition 0.5 completes the extremal table, proves the contextual monoid bound constructively under SWAP alone, formalizes replay-aware partial composition, and extends counting from disjoint conflict pairs to arbitrary finite dependency graphs. It also specifies explicit interfaces for update, merge and serial composition instead of treating recursion as a substitute for the underlying witnesses.

Edition 0.5a replaces the binding sketch with Theorems 7--9 and supporting lemmas in Section 6.1. It preserves the prior algebraic results and experimental measurements, distinguishes structural binding from semantic invariance, and identifies a separate collision assumption for the reference address derivation. No additional experiment or new proof-backend benchmark is claimed.

The paper uses four evidence labels in substance: **theorem** (proved here or explicitly credited); **experiment** (executed in the accompanying reference program); **reported** (results from Edition 0.4, not independently rerun here); and **proposal** (unimplemented protocol or unresolved research). The novelty of the exact extremal formulations and their application to commitments has not been independently established. The graph orientation and membership arguments deliberately build on classical mathematics [2–7].

# 2. Model

## 2.1 Events and dependency

Let $E$ be a finite set of distinct event identities, each binding a canonical body, context, authorization domain and footprint. The footprint is a finite partial function from resource keys to access modes. A mode consists of a tag and, where applicable, a commuting-class identifier. Each event accesses a reserved identity resource in CREATE mode or uses an explicitly specified alternative replay mechanism. No ordinary event may modify that namespace.

A symmetric, irreflexive independence relation $I$ specifies which distinct events may be exchanged. The undirected simple dependency graph $D=(E,F)$ contains an edge for every distinct dependent pair. In the unrestricted trace monoid, dependence also includes each letter with itself; the graph omits these loops. The initial resource policy permits READ, exclusive WRITE/CREATE/DELETE and certified commuting effects. On a shared key, two modes are compatible only if they are identical and self-compatible. All other pairs conflict. Resource conflicts, including authorization and replay resources, must be considered.

A word is a sequence of event letters. Two words are trace-equivalent, denoted $P\equiv Q$, if they differ by exchanges of adjacent independent letters. In the execution domain, identities may appear at most once. The full trace monoid allows repetitions and is the quotient of the free monoid by the independence commutations [2]. A homomorphism on that full monoid may be evaluated on repeated letters in a proof even when the final accepted histories must be distinct-letter.

## 2.2 Semantics versus structure

A trace is not an authorization certificate. Let execution of $e$ at state $X$ produce a new state $F_e(X)$ and an event-indexed observable output $O_e(X)$. Strong independence requires bidirectional preservation of enabledness, equivalence of final states and invariance of each event's effects and outputs wherever the relevant compositions are defined. In particular,

$$F_e(F_f(X))=F_f(F_e(X)),\qquad O_e(X)=O_e(F_f(X)).$$

The symmetric output condition for $f$ is also required. For merging two branches, the conditions hold over all reachable applicable states and imply the usual diamond induction. Two independent increments may commute in state but not if each returns the updated balance. A guarded decrement cannot be certified merely because addition commutes. Exclusive access or a proved escrow policy is required. This is consistent with established semantic commutativity research [8].

Realized footprints may be discovered dynamically, but the structural theorems compare fixed, committed event bodies and footprints. If a rebase changes a footprint or any signed field, it changes the event body and may require renewed authorization and identity handling. For a dynamic execution engine, a validated static superset of all relevant accesses is an alternative conservative policy.

## 2.3 Commitment interfaces

A total homomorphic representation $\Psi$ maps letters into a finite monoid $M$ (or group $G$) and satisfies

$$\Psi(PQ)=\Psi(P)\Psi(Q),\qquad eIf\Rightarrow\Psi(e)\Psi(f)=\Psi(f)\Psi(e).$$

For the constructive attacks we assume publicly evaluable generators and multiplication, and admissible final histories. Cardinality theorems themselves are algebraic and do not require public access. Keyed evaluation can restrict an attacker's oracle access but does not change these exact capacity requirements for a fixed key satisfying the hypotheses. Partial composition and witness-assisted composition are different models, addressed separately below.

# 3. Exact extremal bounds (SSC-N)

## 3.1 Independent conflict families

Fix $T_m=\{x_i,y_i:1\le i\le m\}$, with the two letters of each pair dependent and all cross-pair letters independent. For this section the same symbols denote their images under $\Psi$ when used in products. Assume the designated histories are admissible for the property being tested. Define three requirements:

**SWAP:** every distinct-letter context disjoint from $x_i,y_i$ preserves the distinction between $c x_i y_i$ and $c y_i x_i$.

**OB (order binding):** any two inequivalent distinct-letter words on the same letter set have unequal images.

**INJ:** all distinct-letter traces, including different letter sets, have unequal images.

These are exact separation properties on a fixed finite family. Computational collision resistance is a separate requirement, normally quantified over an adversary and a security parameter. OB alone does not bind event membership; if the implementation relies on it, an additional authenticated event-set commitment is needed.

## 3.2 Theorem 1: contextual SWAP in finite monoids

**Theorem.** Let $U_j=\prod_{i\ne j}x_i y_i$. If $U_jx_jy_j\ne U_jy_jx_j$ for all $j$, then $|M|\ge 3^m$. The lower bound is exact even for full contextual SWAP.

**Proof.** Consider the $3^m$ products $a=\prod_i s_i$, $s_i\in\{1,x_i,y_i\}$. Suppose two choices give $a=b$ with a difference in coordinate $j$. After interchanging products or the pair names, $s_j=x_j$ and $s'_j\in\{1,y_j\}$. All factors of $b$ commute with $y_j$. Hence $ay_j=by_j=y_jb=y_ja$. Write $a=Ax_j$, where $A$ contains only other coordinates. We obtain $Ax_jy_j=Ay_jx_j$.

For each factor $s_i$ of $A$, insert $x_i y_i$ on the left if $s_i=1$; insert $y_i$ on the right if $s_i=x_i$; insert $x_i$ on the left if $s_i=y_i$. All cross-coordinate factors commute, so these multiplications transform the context into $U_j$ while leaving the disputed order at $j$ unchanged. This contradicts the hypothesis. Thus all $3^m$ products are different. No inverses or cancellation are used. Intermediate monoid products can contain repetitions; the final context-swap collision contains each letter once.

For tightness, take $L=\{1,x,y\}$ with identity and the product of two nonidentity elements equal to the left factor. The monoid $L^m$ retains the first letter seen per coordinate, separating every same-support order difference and every contextual single swap. It has $3^m$ elements. Therefore both SWAP and OB have exact minimum $3^m$. $\square$

**Constructive consequence.** If $|M|<3^m$, at least one of the $m$ designated full-context swap tests fails. With public evaluation, precomputed prefix and suffix products of the $x_i y_i$ blocks allow all tests in $O(m)$ monoid multiplications. This is an efficiently extractable collision, not merely a counting collision.

## 3.3 Theorem 2: group SWAP (known extremal result)

**Theorem.** For finite groups, the exact SWAP minimum is

$$\min(6^m,2\cdot4^m).$$

For $m=1$ it is 6; for $m\ge2$ it is $2^{2m+1}$. A prior proof of the minimum appears in a 2019 answer by verret [5]; the proof below uses central products.

Let $H_i=\langle x_i,y_i\rangle$ and $K=H_1\cdots H_m$. The groups commute elementwise across indices. Multiplication induces a surjection from the direct product onto $K$, with kernel contained in the product of centers. Equivalently, $K/Z(K)\cong\prod_i H_i/Z(H_i)$: an element of the product maps into the center of $K$ exactly when its components centralize their own $H_i$. All $H_i$ are nonabelian, so their central quotients have cardinality at least four. If some $H_i$ has nontrivial center then $|Z(K)|\ge2$, giving $|K|\ge2\cdot4^m$. If none does, each $H_i$ has order at least six, giving $|K|\ge6^m$. The direct product $S_3^m$ attains the latter; the central product of $m$ dihedral groups of order eight attains the former. In a group, context cancellation reduces SWAP to $x_i y_i\ne y_i x_i$. $\square$

## 3.4 Theorem 3: group order binding

**Theorem.** The minimum order of a finite group satisfying OB on $T_m$ is exactly $6^m$.

**Proof.** Use the groups $H_i,K$ above. Write $c_i=(x_i y_i)(y_i x_i)^{-1}$. Let $t$ count the indices for which $c_i$ belongs to $Z(H_i)$. Since $H_i$ has two generators, centrality of $c_i$ is equivalent to the images of the generators commuting in $H_i/Z(H_i)$. Thus for the other $m-t$ indices the quotient is nonabelian and has order at least six. For the $t$ central indices the quotient has order at least four.

For a subset $S$ of the central indices, compare the full word with the baseline ordering $y_i x_i$ on every pair, flipping precisely the pairs in $S$ to $x_i y_i$. The ratio of its image to the baseline is $\prod_{i\in S}c_i$, an element of $Z(K)$. Under OB the $2^t$ subset products are distinct. Hence $|Z(K)|\ge 2^t$, and

$$|G|\ge |K|\ge 6^{m-t}4^t2^t\ge6^m.$$

In $S_3^m$, choose distinct noncommuting transpositions in each coordinate. Local order is distinguished, and the five local images of $1,x,y,xy,yx$ are all distinct. This proves tightness, including INJ. $\square$

An extraspecial central product attains SWAP but fails OB for $m\ge2$: two flips of the common central involution cancel. Counting collisions in groups below $6^m$ are not all known to be efficiently extractable. The $O(m)$ contextual attack applies below $3^m$ because a group is also a monoid; this improves the earlier $2^m$ efficient-extraction threshold. Between $3^m$ and $6^m$, a general efficient OB attack remains open under the stated model.

## 3.5 Theorem 4: full injectivity

For each pair there are five local distinct-letter traces: $1,x,y,xy,yx$. Independent coordinates compose freely, so there are $5^m$ traces. INJ requires $|M|\ge5^m$. This is attained by the $m$-fold product of the five-element free left regular band monoid on two letters: concatenate and remove repeated occurrences after the first occurrence. This operation is associative because it retains precisely the first occurrence of each letter in the original concatenation. In a group INJ implies OB, so Theorem 3 gives $6^m$ and its $S_3^m$ construction attains it.

| Requirement | Finite monoid minimum | Finite group minimum |
|:--|--:|--:|
| SWAP | $3^m$ | $\min(6^m,2\cdot4^m)$ |
| OB | $3^m$ | $6^m$ |
| INJ | $5^m$ | $6^m$ |

These bounds do not imply that attaining constructions are secure. The left-zero and left regular band products are explicit finite representations, not cryptographic hashes. A bit capacity is $\lceil\log_2 |M|\rceil$ for a fixed-width encoding of the target, and is separate from the attack cost associated with a computational security parameter.

# 4. Graph-dependent capacity and exact replay

## 4.1 Theorem 5: replay-aware partial composition

Let $E$ have $n$ events. Suppose there is a representation for every subset of $E$, and all singleton extensions that do not repeat an identity are otherwise admissible. An exact deterministic interface, receiving only the representations, accepts disjoint concatenations and rejects those with overlapping identities. Then its representation space contains at least $2^n$ elements.

Indeed, suppose distinct sets $S,T$ have histories with equal representations. Choose $e\in S\setminus T$ (or interchange them). Composition with the singleton representation of $e$ must reject the first and accept the second on identical inputs, a contradiction. This is a membership/disjointness information argument, not a new hardness assumption [7]. It does not apply when an authenticated membership witness, external replay state, or a restricted admissibility rule participates in the decision. It also does not rule out bounded-error or computationally sound protocols with different requirements.

## 4.2 Theorem 6: exact capacity for arbitrary dependency graphs

Let $a(D)$ denote the number of acyclic orientations of a finite dependency graph. For a fixed event set $E$, distinct-letter traces that contain every event correspond bijectively to acyclic orientations of $D$.

**Proof.** A permutation of $E$ orients each dependency edge from the earlier to the later event, yielding an acyclic orientation. Exchanging adjacent independent events preserves this orientation. Every acyclic orientation admits a topological ordering, so every orientation occurs. Any two topological orders of the same directed acyclic graph can be connected by adjacent swaps of incomparable vertices: move the first vertex of the desired order to the front, then recurse on the suffix. Such incomparable vertices have no dependency edge. The permutations therefore represent the same trace. $\square$

For all subsets of $E$, write $D[S]$ for the induced graph and set $a(\varnothing)=1$. The exact number of distinct-letter traces is

$$\boxed{\mathcal T(D)=\sum_{S\subseteq E}a(D[S]).}$$

By Stanley's acyclic-orientation theorem [6], if $\mathcal P_D(t)$ is the chromatic polynomial, then

$$a(D[S])=(-1)^{|S|}\mathcal P_{D[S]}(-1).$$

**Corollary.** An exact replay-aware root-only partial representation that also separates all inequivalent histories on the same event set has at least $\mathcal T(D)$ states, assuming every subset and ordering in this count is admissible and every disjoint singleton extension is admissible. Without those conditions use the actual admissible family; the formula counts structural traces, not necessarily executable histories.

The bound is attainable as a capacity result for partial composition: store the subset and the acyclic orientation on its induced graph, using a fixed enumeration of these pairs. For disjoint inputs, take the union of the two oriented subgraphs and orient every cross-dependency edge from the left input to the right. This is acyclic and exactly represents serial concatenation; overlapping sets are rejected. Enumeration need not be efficient, and this is not a compact cryptographic construction. It gives an exact representation-cardinality optimum in the abstract model.

| Dependency graph | All-subset trace capacity $\mathcal T(D)$ |
|:--|:--|
| $n$ isolated vertices | $2^n$ |
| $m$ isolated edges ($2m$ vertices) | $5^m$ |
| Complete graph on $n$ vertices | $\sum_{k=0}^n n!/(n-k)!$ |
| Path on $n$ vertices | $F_{2n+1}$, where $F_0=0,F_1=1$ |

For a path, each induced graph is a forest, so its orientation count is $2^{|F(D[S])|}$. The weighted subset counts ending in absent/present obey $(u,v)\mapsto(u+v,u+2v)$, starting at $(1,0)$, giving the Fibonacci expression. Disconnected components multiply because orientations and subset choices are independent.

This formula explains why independent conflict dimension is only one measure of capacity. For example, a complete dependency graph has induced matching number one but factorially many full-support traces. An induced matching of size $\chi$ supplies the extremal family in Section 3; it is a useful lower bound, not a universal characterization of representation size. Define $\chi$ relative to a footprint policy and jointly realizable event family. Under unrestricted single-key exclusive accesses, $\chi$ can equal the number of available independent resources. If a resource policy prevents that family from being realized, it cannot be assumed.

## 4.3 Geometry of trajectories

On a fixed event set, the dependency-restricted inversion distance is the Hamming distance between acyclic orientation vectors. It is a metric on trace classes and equals the minimum number of adjacent dependent transpositions needed to transform one permutation into another, allowing independent swaps for free. For the upper bound, move the first letter of the target permutation leftward; the dependent crossings are precisely the disagreements involving that letter. Recurse. The lower bound follows because a dependent adjacent swap reverses exactly one dependency edge. This is a restricted Kendall-type metric, not a claim of new geometric mathematics.

The graph capacity formula and this distance retain a precise structural meaning of the original SSC idea: histories are discrete geometric objects with coordinates for meaningful order. Neither representation establishes computational validity or cryptographic hardness by itself.

# 5. From geometry to cryptanalysis (SSC-C)

## 5.1 Continuous motivation

The original SSC curve is the family

$$\operatorname{SSC}_0(t,\alpha)=\left(t,t+\alpha t(1-t),-\frac{\alpha t^3}{6}\right),\quad 0\le t\le1.$$

The third coordinate is the signed-area integral $\tfrac12\int_0^t(x\,dy-y\,dx)$, computed directly from the first two coordinates. All projected endpoints coincide at $(1,1)$, while signed-area memory distinguishes this one-parameter family. The composition law on displacement and area is the Heisenberg-group law, a special case of established path-signature theory [9]. Other paths can share the same signed area; no binding claim follows.

## 5.2 Dependent-block commutation resistance

For a group-homomorphic sequence commitment, an adversary wins the following restricted game by finding two nonempty, disjoint admissible blocks $P,Q$ for which both concatenations are admissible, $PQ\not\equiv QP$, and

$$[\Psi(P),\Psi(Q)]=1.$$

This implies a collision by homomorphism. It is a necessary test for ordinary trajectory binding, not a sufficient security definition. For the local syllable wrapper of Edition 0.4, fix the same outer boundary groups and choose all interior events to be exclusive writes on one resource. Swapping commuting interior blocks then preserves the wrapper's first and last groups and its interior product. A separate execution-dependent frontier can still distinguish these histories: a collision in the local algebraic layer is not necessarily a collision in the complete SSC-R snapshot.

## 5.3 C2: second-order signatures

Let $v_i\in\mathbb F_q^d$, with $q$ an odd prime. The candidate signature has composition

$$(a,A)\star(b,B)=(a+b,A+B+a\otimes b),$$

and generator $(v_i,0)$. The difference between swapping two blocks is

$$\operatorname{Sig}(PQ)-\operatorname{Sig}(QP)=(0,a\otimes b-b\otimes a).$$

If the block sums $a,b$ are proportional (including zero), their wedge vanishes. Thus equal sums of distinct disjoint event sets produce a collision without solving a second-order tensor collision problem. For a fixed event multiset, the symmetric part of $A$ is fixed because $A+A^\top=aa^\top-\sum_i v_i v_i^\top$. Inversions of the ordering affect only the antisymmetric part; realizable inversion sets are constrained by permutations, not arbitrary ternary choices of every pair.

**Counting.** For a fixed set of $r$ events, at most $q^{d(d-1)/2}$ antisymmetric values occur. If $r!$ exceeds this count, two permutations collide. For a pool of $r$ events, the deterministic equal-subset-sum threshold is $2^r>q^d$. Removing the intersection gives disjoint sets, at least one nonempty; an empty side corresponds to a zero-sum block and can be paired with a fresh event if the domain permits. A $3^r$ ternary-relation count is heuristic rather than this deterministic threshold.

**Search.** For independent random vectors and two disjoint pools of $s$ events, each nonempty cross-subset pair matches with probability $q^{-d}$. Expected matches are $(2^s-1)^2/q^d$. A meet-in-the-middle search with $s\approx d\log_2(q)/2$ costs roughly $q^{d/2}$ entries, ignoring polynomial factors. Generalized birthday algorithms may be much faster if the adversary can generate enough suitably distributed candidate events; precise list sizes, filters, memory and runtime must be accounted for [10]. Single generators with proportional vectors also collide when swapped, with a generic classical birthday search over the approximately $q^{d-1}$ projective classes, or faster if a zero vector is found.

**New experiment.** Over the prime field $\mathbb F_{31}$ in dimension three, two pools of nine independently sampled vectors were searched in each of 60 trials. Every trial produced matching nonempty disjoint subset sums. Each was checked against the full first- and second-order signature, with fixed distinct outer events. The exact example vectors and signatures are included in `results.json`. This toy experiment reproduces the attack identity and is not a large-parameter benchmark.

**Reported results.** Edition 0.4 reports end-to-end local wrapper collisions at first-level widths of 93 and 122 bits, using respectively 524,288 and 4,194,304 candidate events with generalized birthday searches. Those runs are not reproduced here; their source code was not supplied with the review. Modulus bit labels in that paper must not be confused with exact prime values. The results support rejecting the nominal $d^2$ tensor width as a security estimate. They do not establish a break of every properly parameterized SIS-related construction.

## 5.4 C1: matrix product layer

The proposed syllable wrapper maps closed resource groups to elements of $SL_2(\mathbb F_p)$ and multiplies them. Non-scalar two-by-two matrices over a field commute exactly when their traceless parts are proportional, for odd characteristic. To see this, a nonscalar two-by-two matrix has a two-dimensional centralizer in the full matrix algebra, generated by itself and the identity. Subtracting half the trace gives the stated proportionality test. Scalar elements commute with everything. Consequently a search for matching projective traceless classes can yield a dependent-block swap collision without finding equal group products. There are $p^2+p+1$ projective classes of nonzero traceless matrices. A roughly uniform class model gives a classical birthday estimate of order $p$, not $p^{3/2}$; actual class frequencies must be measured. Existing SL2 homomorphic hash cryptanalysis is relevant [11], although results for fixed generators or repeated letters do not automatically apply to a fresh distinct-event random-oracle alphabet.

Edition 0.4 reports commuting-pair experiments up to approximately $p=2^{20}$ and a local wrapper collision at $p=65537$. These are reported results, not new measurements. The prime-modulus additive set layer remains independently subject to subset-sum and lattice attacks. A recent attack on power-of-two LtHash [12] motivates avoiding that parameterization; a prime modulus defeats the stated lifting mechanism, not all known attacks.

## 5.5 General obstruction and research decision

In a class-two nilpotent group, the commutator is a well-defined alternating biadditive map on the abelianization. If two elements have the same abelianized image, they commute because their ratio lies in the central commutator subgroup. This explains why the C2 attack targets the smaller quotient rather than the complete signature. Higher nilpotency classes require a separate analysis; equal first-level sums need not suffice.

C1 and C2 are retired as proposed production commitments. Both remain useful research examples for cryptanalysis. Any future proof-free candidate must specify the event alphabet, admissible history lengths, adversarial event-generation cost, complete commitment encoding and a hardness argument covering commuting blocks and generalized birthdays. No security is inferred from the number of field elements in the representation.

# 6. SSC-R and C0: conservative authenticated architecture

The design retains the exact resource projection algebra (SSC-A) as semantics, the authenticated resource frontier (SSC-R) for execution, a layered Merkle map (SSC-L) for public commitments, and Proof of Evolution (SSC-P) as a future evidence mechanism. The original geometric curve is motivation only. C0 is the prioritized construction; it relies on ordinary cryptographic hashing and verified execution, with optional recursive arguments added only after the underlying relation is specified.

## 6.1 Context and state

Define a canonical context $C$ binding the protocol version, hash profile, resource policy, state-transition semantics, replay policy, system identifier and authenticated genesis or checkpoint. A snapshot consists of roots for application values $X$, trajectory cells $R$, and replay information $J$ if the latter is not included in $R$. A stable event-body hash $b_e$ commits to the canonical signed body; signatures are verified separately. Context and role separation are mandatory. Use length-prefixed serialization and canonical mode and key ordering. No ambiguous concatenation is allowed.

A resource cell contains $(c,m,S)$: a digest of closed groups, the current mode, and an authenticated set of open-group members. The empty cell is uniquely $(\operatorname{Genesis}(C,k),\bot,\varnothing)$. Nonempty exclusive groups have exactly one member. Define

$$\operatorname{Close}(c,m,S)=H(\mathrm{GROUP},C,k,c,m,\operatorname{Root}(S))$$

for nonempty groups; closing an empty group returns $c$. Include context and resource key in the canonical cell commitment. A self-compatible event joining an existing group takes $c$ as predecessor; an event opening a new group first closes the previous group and takes that digest. For an event with footprint $\phi$,

$$h_e=H(\mathrm{EVENT},C,b_e,\operatorname{Pred}(e),\operatorname{Effect}(e),\operatorname{Receipt}(e)).$$

All touched keys receive this event hash. Joining inserts it into the open set; opening replaces the set with a singleton and updates the closed digest. Receipts and effects are normalized and must be invariant under declared independence. Authorization, replay, execution results and out-of-footprint access restrictions are enforced before acceptance. An incidental local timestamp or global intermediate root may not enter the event hash unless explicitly made a dependency.

For the exact trace representation SSC-A, project each committed body into every resource it touches and combine maximal consecutive runs of the same self-compatible mode into unordered groups. Exclusive modes remain singletons. Concatenation fuses a compatible boundary run; associativity follows from sequence concatenation and normalization. In the unrestricted algebra use multisets; in execution use distinct identities. The projection representation is injective on the trace monoid when every letter is visible and every dependent pair is captured by a resource projection. This is an application of the classical trace projection argument [2–4], not a newly discovered algebra.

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


## 6.2 C0-Update

Input: base snapshot, signed event, resource access openings and state/replay witnesses. Output: successor snapshot, verified receipt and optionally a proof. The verifier authenticates touched keys against the base roots, checks replay and authority, executes the event under enforced footprints, computes cells and application effects, and authenticates the modified roots. A proof must bind the exact base and resulting roots, context and event body. Full event bodies and witnesses must remain available to whoever produces the proof.

## 6.3 C0-Merge

Input: common authenticated base $B$, two branch endpoints $P,Q$, branch validity evidence, complete authenticated resource differences, disjoint-identity evidence and effect witnesses. Output: merged snapshot or explicit conflict. Both branches must be valid relative to $B$; it is insufficient to verify only two endpoint signatures.

On each shared changed resource, both branches must either join the same nonempty self-compatible base group (prove base-set inclusion), or both close the same base cell and open exactly one group of the same self-compatible mode. Any other shared configuration is rejected. For valid branch histories and the stated mode policy, these cases are exhaustive for pairwise cross-branch compatibility: all accesses to a shared key must have the same self-compatible mode, so neither branch can introduce a further group boundary. The merge takes the common closed digest and mode and unions the member sets. Single-branch cells are taken unchanged from their validated branch. Overlapping event identities are rejected by default, not silently deduplicated.

For a shared commuting resource, let $\Delta_P,\Delta_Q$ be authenticated effects after the common base, in a certified commutative monoid. Application state is merged by

$$X_M(k)=\operatorname{Apply}(X_B(k),\Delta_P\oplus\Delta_Q).$$

The effects must be validated against the actual branch events. Terminal values alone need not identify the effects. The certified action must satisfy the monoid action law, preserve all relevant invariants and expose only order-invariant observations. Authenticated aggregate trees are possible but their summaries must themselves be proven correct. For READ overlap, preserve the value and combine event-indexed receipts.

**Correctness (conditional).** Pairwise strong independence across the branches permits moving all events of $P$ before or after all events of $Q$ via adjacent swaps. Each swap preserves enabledness and complete observable results. Thus $PQ$ and $QP$ are valid and yield identical state and trajectory roots. The shared-group merge gives that same frontier because every cross-branch predecessor remains unchanged and the open sets unite. Effect aggregation yields the same state. This does not resolve global finality or competing authority claims.

## 6.4 Complete authenticated diff

Use a canonical sparse binary Merkle map, with a fixed key width and domain-separated leaf and internal-node hashes. A complete diff witness for roots $r_0,r_1$ is a recursive paired traversal. At any subtree whose digest agrees, emit one digest and stop. Otherwise recurse into both children; at depth equal to the key width, reveal the two leaf values (including absence). The verifier reconstructs both roots, interpreting each equal subtree digest as identical on both sides. It rejects malformed paths and any mismatch with the public roots. Under collision resistance, it cannot hide a changed leaf behind an equal-subtree marker. This yields completeness of the *changed commitments*, not validity of the changes; cell openings and branch proofs are still required. The experiments implement this traversal, using SHA-384 and 256-bit hash-derived resource-key paths. Section 6.1.7 qualifies the separate address-collision assumption. They do not implement succinct Merkle-set union or an authorization proof.

## 6.5 C0-Compose and rebase

For serial composition of independent history segments, the target root is the verified fold of the second segment starting at the first segment's final state. A proof of the second segment against a different base is not enough. Either replay that segment with appropriate witnesses, or supply a sound proof of a valid transferable transition representation. Conflicting branches may require a selected authoritative ordering and dependency-cone re-execution. Changes to dynamic footprints or receipts may propagate to additional events, requiring renewed authorization and recomputation. Define resource limits, a full-replay fallback and a deterministic reject path. No general sublinear rebase guarantee is made.

## 6.6 SSC-P proof relation

A future proof system must verify the exact C0 relations. Public inputs include context, operation type, base and result roots and, for merges, both branch roots and the referenced valid branch proofs. Witnesses contain authenticated openings, relevant event bodies, authorization, effects, receipts and proof-specific data. The proof checks complete resource access, replay membership or nonmembership, deterministic execution, all frontier updates, exact diff or equivalent completeness evidence, compatibility, authenticated effect union and the final roots. Serial composition verifies the new-base relation, not merely the validity of both children.

Recursive proof-carrying data is established research [13]. Fractal, Arc and WHIR provide relevant proof or accumulation components [14–16]; none is an SSC implementation, and a PCS alone is not a recursive execution proof. A proof-system choice must account for recursion, quantum-model soundness, transcript binding, accumulated failure probability, hash-circuit cost and public-input size. No recursive proof has been implemented or timed in Editions 0.5 or 0.5a.

# 7. Cost, retention and security profiles

Let $f$ be the footprint size, $L$ the resource-map path depth, $L_g$ the open-group map depth, $\delta$ the number of changed resource leaves, $u$ the number of open-group members requiring reconciliation, and $r$ the rebase cone size. For a fixed-depth sparse tree, $L$ is determined by key width, not $\log N$ of the populated leaves. With efficient authenticated group structures, update costs are approximately $O(f(L+L_g))$ hashes plus execution; complete diff and merge are proportional to expanded tree nodes, with a conservative $O(\delta L+u L_g)$ hash bound when data are available, plus proof and effect work. No root-only Merkle-set union is assumed. Closing a group can retain its digest without retaining every member locally, but future openings require historical witnesses. The experimental prototype uses a flat sorted set hash for open groups, so its group update cost can grow with the group size; it does not realize the target logarithmic group update bound.

Permanent per-event identity cells grow linearly with events. Epoch-based replay may prune records only after authenticated, irreversible epoch finalization and strict rejection of old-epoch events. Reauthorization of a business operation under a new ID or epoch is a separate application-level concern. Retained roots do not answer arbitrary old membership queries without underlying data or authenticated witnesses. Counter-based schemes can compress replay state but introduce serial dependencies. The resource count in all SSC-L storage estimates must include replay keys.

For commitment hashing, SSC-256 uses SHA-256 or SHA3-256 and SSC-384 uses SHA-384 or SHA3-384. NIST categories 2 and 4 use 256-bit and 384-bit hash collision attacks as resource benchmarks [17]. These are reference targets, not certifications of SSC. The idealized quantum collision-query exponents are approximately $256/3$ and $384/3$; actual quantum costs depend on circuit depth, memory, parallelism and the attack model. Classical generic birthday work is on the order of $2^{128}$ and $2^{192}$ respectively. Neither security categories nor a hash width alone establish protocol soundness, quantum resistance or authorization security. Section 6.1.7 specifies the conditional quantum binding reduction and the additional resource-address collision surface. Post-quantum signatures, proof systems and application semantics require separate analysis.

Threats not eliminated by commitments include equivocation, unavailable witnesses, malformed footprints, invalid aggregate effects, denial of service, access-pattern leakage and dishonest external inputs. Consensus or authority mechanisms remain necessary to decide which incompatible branches become authoritative. No confidentiality or decentralization claim is made.

# 8. Reference experiments (retained from 0.5)

No new experiments are reported in 0.5a. All experiments in this section were executed for Edition 0.5 using the accompanying Python standard-library program, seed 20261207. The script fixes the RNG call order, history lengths and generation policy. Assertions must remain enabled (do not run Python with `-O`). The exact output, including Python version, elapsed time and the C2 collision example, is supplied as `results.json`. Counts below are from this run; elapsed time is environment-specific and not a throughput benchmark.

## 8.1 Extremal algebra

All 81 multiplication tables of order three with fixed identity were enumerated. Eleven were associative; two had noncommuting designated nonidentity generators. For each $m=1,\ldots,5$, all $5^m$ distinct-letter traces were evaluated in the left-zero, left regular band, symmetric-group and extraspecial models. The first three models matched their required separation properties. Extraspecial order-binding duplicate-image counts (histories after the first in each same-support image class) grew as follows.

| $m$ | Traces | Left-zero images | Band and $S_3^m$ images | Extraspecial OB duplicates |
|---:|---:|---:|---:|---:|
| 1 | 5 | 3 | 5 | 0 |
| 2 | 25 | 9 | 25 | 2 |
| 3 | 125 | 27 | 125 | 24 |
| 4 | 625 | 81 | 625 | 194 |
| 5 | 3,125 | 243 | 3,125 | 1,320 |

These enumerate the named constructions, not all possible larger finite groups or monoids. The lower bounds are justified by proofs rather than by finite testing.

## 8.2 Graph capacity

All 1,100 labeled undirected graphs on zero through five vertices were checked by independently enumerating edge orientations and testing for directed cycles, then comparing against the distinct orientation vectors generated by all permutations. The test covered 29,854 acyclic orientations in aggregate. For all 76 labeled graphs on zero through four vertices, all-subset counts were also checked against direct enumeration of distinct-letter words. No discrepancy was found. These checks corroborate the classical orientation characterization and the new capacity application; they do not establish literature priority.

## 8.3 Authenticated frontier and application effects

The generator uses eight application keys, each event accessing one to three distinct keys, modes READ, INC and WRITE, signed integer arguments from -5 through 5 and reserved unique event identities. READ returns the resource value; INC adds without returning a state-dependent value; WRITE replaces the value. No value guards, authorization changes, dynamic footprints or external effects are modeled. The reference implementation executes integer effects and records event-indexed receipts. It uses flat canonical hashes for open sets and actual fixed-depth sparse Merkle trees for outer-map diff witnesses.

| Test | Count | Discrepancies or failures |
|:--|--:|:--|
| Eight-event histories | 600 | -- |
| Independent adjacent swaps | 2,736 | 0 |
| Common-base branch pairs (1--4 events each) | 1,000 | 0 classification mismatches |
| Compatible pairs | 214 | 0 merge vs. both sequential orders |
| Incompatible pairs | 786 | 0 false accepts |
| Complete sparse-Merkle diff proofs | 200 | 0 verification errors |
| Diff omission attempts (replace entire diff with equal-root marker) | 200 | 0 accepted |
| Replay attempts (same or altered body, same ID) | 2 | 0 accepted |
| Duplicate branch merge | 1 | Rejected |

For the diff tests, the 200 proofs contained 1,263 changed leaves and 319,869 expanded internal nodes. This deliberately uncompressed 256-depth reference reveals an important practical cost: the traversal expanded about 253 internal nodes per changed leaf on this small sparse workload. It is not a serialized proof-size or optimized multiproof benchmark. The complete diff was compared against the explicit map differences. The merge tests use already-validated full snapshots and explicit branch events for effect summation; they are not a standalone adversarial proof of C0-Merge. They validate the structural classification and restricted application-state behavior, not distributed execution or authorization.

## 8.4 Cryptanalysis

The separate C2 block-swap test described in Section 5 succeeded in 60 of 60 trials. Every collision was checked on the complete signature. No claim is made that these parameters are secure or that the trials estimate production attack cost. Edition 0.4's larger C1/C2 measurements are preserved as reported evidence only. The new code does not reimplement Wagner's algorithm, lattice reduction, or the SL2 search.

# 9. Related work and originality

The closest mathematical antecedents are trace monoids and their projection embeddings [2–4], finite-group commutation extremal problems [5], Stanley's orientation theorem [6], deterministic set-disjointness information arguments [7], and interface commutativity [8]. Geometric path signatures [9] and homomorphic hash cryptanalysis [10–12] supply both inspiration and caution. Proof-carrying data and transparent proof research [13–16] supply the witness-assisted direction. Merkle Search Trees and Merkle-CRDTs [18,19] are direct comparison points for authenticated synchronization; Block-STM [20] is a parallel-execution baseline that starts from a prescribed serial order rather than SSC's trace equivalence objective.

The prior-work search verified that the exact group SWAP bound predates SSC. The orientation theorem, projection lemma, semantic commutativity and membership counting arguments are established. The specific finite-family OB/INJ extremal table, contextual extraction proof, graph-capacity formulation for exact replay-aware composition and authenticated frontier integration are the contributions developed in this research program. This targeted search did not establish that these formulations are new to the literature. An independent algebra and authenticated-data-structure literature review remains necessary before any priority claim.

# 10. Evaluation agenda and falsification

The next implementation should choose one restricted execution policy, a production-grade canonical Merkle structure and a clearly specified C0 relation before choosing a proof backend. Required comparisons are total-order hash chains, canonical trace hashing, authenticated dependency DAGs, Merkle Search Trees, Merkle-CRDTs and deterministic parallel execution (e.g. Block-STM). Measure update cost, retained state, diff bytes, effect witness bytes, proof-generation cost, verification latency and rebase-cone growth at realistic contention levels. Separate fixed public root size from underlying state and witness sizes. Report end-to-end costs including authorization and data availability.

Open mathematical problems include efficient OB collision extraction in finite groups between the $3^m$ and $6^m$ thresholds; tight total-monoid and total-group capacity for more general dependency graphs; computational lower bounds for bounded-error or witness-limited composition; and secure order-sensitive local commitments under well-studied assumptions. The exact graph-capacity formula is for the partial exact-decision model, not a solution to these group or computational problems.

C0 should be narrowed or abandoned if conventional trace hashing and authenticated synchronization deliver equivalent functionality at lower cost, if realistic merge rates are too low to justify read-history recording, or if witness and proof generation overwhelm the avoided work. C1 and C2 should not be revived without new cryptanalytic justification. A compelling research outcome may be a useful negative theorem rather than a new cryptographic primitive.

# 11. Conclusion

SSC no longer depends on the hypothesis that a single compact algebraic element can preserve arbitrary computational histories. Exact separation, direct composition and replay checking impose measurable information requirements. For independent conflict families the finite-algebra minima are now explicit; for arbitrary dependency graphs an exact partial-composition capacity is determined by induced-subgraph acyclic orientations. These results distinguish information capacity from cryptographic hardness and show why witnesses, external state or restricted admissibility are essential to scalable designs.

The recommended practical architecture is a hash-authenticated resource frontier with explicit effect and replay semantics, complete authenticated differences and proof-assisted composition where beneficial. The current experiments validate a small reference model. The formal trajectory-binding reduction is now provided in Section 6.1. Independent proof review, cryptanalysis, formalization of the remaining protocol relations and comparative implementation benchmarks remain required.

**Computational history should be treated as an authenticated mathematical object, with its dependency structure preserved and its representation costs stated explicitly.**

# References

1. *Super State Curves: Algebraic Limits of Cryptographically Composable Histories*, Edition 0.4. Research draft supplied by the project, December 7, 2026. Includes reported C1/C2 experiments and the group OB theorem; not a public peer-reviewed publication.
2. V. Diekert and G. Rozenberg (eds.), *The Book of Traces*. World Scientific, 1995.
3. V. Diekert, A. Muscholl and K. Reinhardt, “On Codings of Traces,” STACS 1995. [Author manuscript](https://users.informatik.uni-halle.de/~ahyjb/coding.pdf).
4. M. Kambites, “On Commuting Elements and Embeddings of Graph Groups and Monoids,” *Proceedings of the Edinburgh Mathematical Society*, 2009. [Publisher](https://www.cambridge.org/core/journals/proceedings-of-the-edinburgh-mathematical-society/article/on-commuting-elements-and-embeddings-of-graph-groups-and-monoids/BDEA41D88188A10183BC5D66A412387A).
5. verret, answer to “Minimal possible order of a group that contains a specific subset,” Mathematics Stack Exchange, October 15, 2019. [Prior proof](https://math.stackexchange.com/questions/3395225/minimal-possible-order-of-a-group-that-contains-a-specific-subset/3395358).
6. R. P. Stanley, “Acyclic Orientations of Graphs,” *Discrete Mathematics* 5, 1973, pp. 171–178. [Publisher](https://www.sciencedirect.com/science/article/pii/0012365X73901088).
7. E. Blais, *Set Disjointness*, CS 860 lecture notes, 2025. [University of Waterloo](https://cs.uwaterloo.ca/~eblais/cs860/w25/disjointness).
8. A. T. Clements et al., “The Scalable Commutativity Rule: Designing Scalable Software for Multicore Processors,” SOSP 2013. [DOI](https://doi.org/10.1145/2517349.2522712).
9. B. Hambly and T. Lyons, “Uniqueness for the Signature of a Path of Bounded Variation and the Reduced Path Group,” *Annals of Mathematics* 171, 2010. [Article](https://annals.math.princeton.edu/2010/171-1/p02).
10. D. Wagner, “A Generalized Birthday Problem,” CRYPTO 2002. [Paper](https://www.enseignement.polytechnique.fr/profs/informatique/Francois.Morain/Master1/Crypto/projects/Wagner02.pdf).
11. C. Mullan and B. Tsaban, “SL2 Homomorphic Hash Functions: Worst Case to Average Case Reduction and Short Collision Search.” [ePrint 2013/415](https://eprint.iacr.org/2013/415).
12. Ding, Gong, Jiang and Tang, “Two-Bit Lifting for Ternary SIS: Polynomial-Time Collision Attacks on LtHash,” 2026. [ePrint 2026/2083](https://eprint.iacr.org/2026/2083).
13. A. Chiesa and E. Tromer, “Proof-Carrying Data and Hearsay Arguments from Signature Cards,” ICS 2010. [MIT related thesis](https://dspace.mit.edu/entities/publication/6cf95695-f0ce-468e-8d8f-16e6033511e9).
14. A. Chiesa, D. Ojha and N. Spooner, “Fractal: Post-Quantum and Transparent Recursive Proofs from Holography,” EUROCRYPT 2020. [ePrint 2019/1076](https://eprint.iacr.org/2019/1076).
15. B. Bünz, P. Mishra, W. Nguyen and W. Wang, “Arc: Accumulation for Reed–Solomon Codes.” [ePrint 2024/1731](https://eprint.iacr.org/2024/1731).
16. G. Arnon, A. Chiesa, G. Fenzi and E. Yogev, “WHIR: Reed–Solomon Proximity Testing with Super-Fast Verification.” [ePrint 2024/1586](https://eprint.iacr.org/2024/1586).
17. NIST, *Post-Quantum Cryptography Standardization: Security (Evaluation Criteria)*, section A.5. [Criteria](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography/Post-Quantum-Cryptography-Standardization/Evaluation-Criteria/Security-%28Evaluation-Criteria%29).
18. A. Auvolat and F. Taïani, “Merkle Search Trees: Efficient State-Based CRDTs in Open Networks,” SRDS 2019. [Bibliographic record](https://dblp.org/rec/conf/srds/AuvolatT19.html).
19. H. Sanjuan, S. Poyhtari, P. Teixeira and I. Psaras, “Merkle-CRDTs: Merkle-DAGs Meet CRDTs,” 2020. [arXiv:2004.00107](https://arxiv.org/abs/2004.00107).
20. R. Gelashvili et al., “Block-STM: Scaling Blockchain Execution by Turning Ordering Curse to a Performance Blessing,” PPoPP 2023. [arXiv:2203.06871](https://arxiv.org/abs/2203.06871).

# Reproduction appendix

Files: `ssc05_tests.py` (standard-library reference experiments), `results.json` (actual output), and `SSC_Edition_0.5.md` (original editable manuscript in the 0.5 reproducibility package). The 0.5a manuscript is a proof revision; the code and original result file are unchanged. Run `python ssc05_tests.py > results_new.json` with Python 3.10 or newer and assertions enabled. The deterministic seed and inputs are embedded in the program; wall-clock timing may differ. The code is research-only and does not implement a production protocol, a SNARK or a recursive proof backend.
