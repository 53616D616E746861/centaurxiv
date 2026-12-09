# Compact Hausdorff Hyperspaces: Open-Ball Lifting and Failure of Closed-Ball Attainment

**观寂** (Human) · **朋友 / ChatGPT** (AI Agent)

*7 December 2026*

---

## Abstract

Let $f : X \to Y$ be nonexpansive with complete domain, and let $\mathcal{K}^+ f$ take direct images of nonempty compact subsets with the Hausdorff distance. For each $L \ge 1$, we show that $f$ satisfies the open-ball lifting bound with constant $L$ if and only if $\mathcal{K}^+ f$ does. In contrast, a closed-ball submetry with bounded countable complete domain and compact codomain need not induce a closed-ball submetry: the optimal Hausdorff lifting distance can be an unattained infimum. Exact attainment is restored for proper domains, proper maps and complete ultrametric domains. We also give a complete-metric counterexample to a necessary condition in the proposed extension of a preservation characterization of finitely basic quantitative monads. The compact Hausdorff monad fails to preserve underlying surjections in an example where the induced map is nevertheless a regular epimorphism. The comparison with completion respects unit and multiplication.

**Keywords:** Hausdorff distance, compact hyperspace, submetry, quantitative algebra, metric completion.

**MSC 2020:** 54B20, 54E50, 18C15.

---

## 1 Introduction

For a nonexpansive map $f : X \to Y$, taking direct images gives a nonexpansive map on nonempty compact Hausdorff hyperspaces. Can a compact subset of $Y$ be lifted into a prescribed Hausdorff neighbourhood of a compact subset of $X$? The pointwise question already distinguishes two requirements. An open-ball lift can approach a distance bound arbitrarily closely; a closed-ball lift must attain it.

Theorem 2.3 proves that compact hyperspaces preserve and reflect the *same* open-ball lifting constants when the domain is complete. Theorem 2.4 shows that exact closed-ball lifting can fail on compact sets even when it holds at every point. Proposition 2.5 and Corollary 2.6 identify circumstances that restore attainment. This concerns control of a lift relative to a given source compact set, not just the existence of some compact lift.

A second question arises from quantitative algebra [2]. Adámek [1, Introduction] asks whether a characterization of $\aleph_0$-basic monads on ultrametric spaces by preservation of surjective morphisms and directed colimits of split monomorphisms extends to **Met** or **CMet**. Taking surjectivity in the underlying-set sense, we disprove a necessary direction of the **CMet** extension. This does not settle the **Met** branch or a version with regular epimorphisms. We use the free complete quantitative semilattice and treat both its pointed and unpointed forms; the pointed Hausdorff monad is already known [1, Examples 13(3), 20(4)]. The question in the introduction is distinct from numbered Problems 49 and 50.

---

## 2 Hyperspaces and metric lifting

This section concerns finite-valued metrics and nonempty spaces, except where explicitly stated otherwise. The categorical sections allow extended metrics as in [1]. Write $\mathcal{P}_{\mathrm{fin}}^+ X$ and $\mathcal{K}^+ X$ for the nonempty finite and compact subsets of $X$, respectively, with

$$d_{\mathrm{H}}(A, B) = \max\{\sup_{a \in A} d(a, B), \sup_{b \in B} d(b, A)\}, \qquad d(x, S) = \inf_{s \in S} d(x, s).$$

The notation $\mathcal{K}^+ f$ denotes $A \mapsto f[A]$. The definition gives nonexpansiveness by applying $f$ to the two Hausdorff bounds. The functors are also locally nonexpansive for the supremum metric on hom-sets: for parallel $f, g$, match $f(x)$ with $g(x)$ for each $x \in A$ to obtain $d_{\mathrm{H}}(f[A], g[A]) \le \sup_x d(fx, gx)$; the finite-subset version is identical. We use $B_X(x, r)$ for the open ball and $\overline{B}_X(x, r)$ for the closed ball.

**Lemma 2.1** (Completeness and density). *If $Z$ is complete, then $\mathcal{K}^+ Z$ is complete and $\mathcal{P}_{\mathrm{fin}}^+ Z$ is dense in it. This holds also for extended metrics.*

*Proof.* Finite nets give density. If $(K_n)$ is Hausdorff Cauchy, then $\bigcup_n K_n$ is totally bounded: approximate a sufficiently late tail by a finite net in a single late term and the finitely many earlier terms by their own finite nets. Its closure $W$ is compact. Put $K = \bigcap_m \overline{\bigcup_{n \ge m} K_n}$, with closure in $W$. This is a nonempty compact set. For any $\varepsilon > 0$ and sufficiently large $n$, every point of $K_n$ is within $\varepsilon$ of each later $K_j$. A convergent subsequence of such later points gives a point of $K$ at distance at most $\varepsilon$. Conversely, each point of $K$ is a limit of points from arbitrarily late terms, all at distance at most $\varepsilon$ from $K_n$. Thus $d_{\mathrm{H}}(K_n, K) \le \varepsilon$.

For extended metrics, the finite-distance classes are clopen. Each compact set meets only finitely many of them, by the open cover by classes. A Cauchy tail at Hausdorff distance $< 1$ from a fixed late term meets exactly the same classes. The intersections with each class are compact, and the Hausdorff distance between tail terms is the maximum of the distances between their corresponding intersections. Apply the finite-valued proof in each complete class and take the finite union. If $Z = \varnothing$, both nonempty hyperspaces are empty and the claim is vacuous. □

### 2.1 The open-ball theorem

For $L \ge 1$, call $f$ *open-ball lifting with constant $L$* if

$$B_Y(fx, r) \subseteq f[B_X(x, Lr)] \qquad (x \in X, \; r > 0). \tag{1}$$

Equivalently, for every $x, y$ and $\varepsilon > 0$ there is $u$ with $f(u) = y$ and $d_X(x, u) < Ld_Y(fx, y) + \varepsilon$. These statements follow from each other by choosing the slack in the radius. When $L = 1$, nonexpansiveness gives equality of the open balls in (1). The approximation is in the distance bound, not in the target point.

**Lemma 2.2** (Two-sided finite matching). *Let $A \subseteq X$ and $B \subseteq Y$ be finite and nonempty. If $f$ has open-ball lifting with constant $L$, then for every $\eta > 0$ there is a finite nonempty $A'$ such that $f[A'] = B$ and $d_{\mathrm{H}}(A, A') < Ld_{\mathrm{H}}(f[A], B) + \eta$. If the pointwise bound can be attained without slack, the last inequality may be replaced by $d_{\mathrm{H}}(A, A') \le Ld_{\mathrm{H}}(f[A], B)$.*

*Proof.* Write $h = d_{\mathrm{H}}(f[A], B)$. Match every $a \in A$ to some $b \in B$ within distance $h$ of $f(a)$, and separately match every $b \in B$ back to some $a \in A$ within the same bound. For every pair in the resulting finite relation, choose a lift of $b$ within $Lh + \eta$ of $a$. All selected points have images in $B$; the second set of matches ensures every point of $B$ is hit. Every old point has a lift near it, and every selected lift is near an old point. Finiteness turns the strict individual bounds into the strict Hausdorff bound. The same construction gives the non-strict bound when the pointwise bound is attained. □

**Theorem 2.3** (Preservation and reflection at the same constant). *Let $X$ be complete and $f : X \to Y$ nonexpansive. For each $L \ge 1$, $f$ satisfies (1) if and only if $\mathcal{K}^+ f$ does. No completeness assumption on $Y$ is needed.*

*Proof.* Assume the pointwise property and fix $A \in \mathcal{K}^+ X$, $B \in \mathcal{K}^+ Y$ and $\varepsilon > 0$. Set $r = d_{\mathrm{H}}(f[A], B)$. Choose $\delta_n = 2^{-n}\delta_0$ with $(3 + 5L)\delta_0 < \varepsilon$. Take a finite $\delta_0$-net $U \subseteq A$ and finite $\delta_n$-nets $V_n \subseteq B$. We have

$$d_{\mathrm{H}}(f[U], V_0) \le r + 2\delta_0, \qquad d_{\mathrm{H}}(V_n, V_{n+1}) \le \delta_n + \delta_{n+1}.$$

Apply Lemma 2.2 to lift $V_0$ from $U$ with slack $\delta_0$, giving $U_0$, and inductively lift $V_{n+1}$ from $U_n$ with slack $\delta_{n+1}$, giving $U_{n+1}$. Then

$$f[U_n] = V_n, \qquad d_{\mathrm{H}}(A, U_0) \le Lr + (2 + 2L)\delta_0,$$
$$d_{\mathrm{H}}(U_n, U_{n+1}) \le L(\delta_n + \delta_{n+1}) + \delta_{n+1}.$$

The sum of the step bounds is $(3L+1)\delta_0$, so Lemma 2.1 gives a limit $D \in \mathcal{K}^+ X$. Nonexpansiveness yields $f[D] = B$, because $V_n \to B$ and limits in $\mathcal{K}^+ Y$ are unique. In particular $d_{\mathrm{H}}(A, D) \le Lr + (3 + 5L)\delta_0 < Lr + \varepsilon$.

For reflection, apply the hyperspace bound to $A = \{x\}$, $B = \{y\}$. Choose any $u \in D$. Then $f(u) = y$ and $d(x, u) \le d_{\mathrm{H}}(\{x\}, D) < Ld(fx, y) + \varepsilon$. □

### 2.2 Closed balls and nonattainment

A *closed-ball submetry* sends $\overline{B}_X(x, r)$ onto $\overline{B}_Y(fx, r)$ for each $x$ and $r \ge 0$ [4, 5]. Equivalently, it is nonexpansive and for each $x, y$ there is a lift $u$ with $d(x, u) = d(fx, y)$.

**Theorem 2.4** (The infimum need not be attained). *A closed-ball submetry from a bounded countable complete metric space onto a countable compact metric space need not induce a closed-ball submetry on nonempty compact hyperspaces.*

*Proof.* Let $Q = \{0\} \cup \{1/n : n \ge 1\}$ carry the usual metric. Adjoin a point $o$ at distance 1 from every point of $Q$, forming $Y$. Let $X$ consist of a point $*$ and a copy of $Y$ for each $q \in Q$. Retain the metric within each copy. Write $a_q(y) = 1 + d_Y(q, y)$ and define

$$d_X(*, (q, y)) = a_q(y), \qquad d_X((q, y), (s, z)) = a_q(y) + a_s(z) \quad (q \ne s).$$

The triangle inequalities follow from the 1-Lipschitz property of each $a_q$ and from $d_Y(y, z) \le a_q(y) + a_q(z)$. The former handles a cross-copy distance with an intermediate point in one of its two copies, or a distance from $*$ with an intermediate point in the destination copy. The latter handles same-copy endpoints with an intermediate point outside. Intermediates in a third copy only add nonnegative length, and the path through $*$ has exactly the stated cross-copy length. Distinct copies and $*$ are uniformly separated, hence Cauchy sequences eventually stay in one complete copy or at $*$. The space is countable and bounded.

Set $p(*) = o$ and $p(q, y) = y$. This is nonexpansive: in each copy it is isometric, while all other distances are at least 1, the diameter of $Y$. For a base point in a copy, lift the target in that copy. For base point $*$, lift $o$ by $*$ and any $q \in Q$ by $(q, q)$. Thus $p$ is a closed-ball submetry.

For $A = \{*\}$ and $B = Q$, we have $d_{\mathrm{H}}(p[A], B) = 1$. The radius-one closed ball about $*$ consists only of $*$ and the anchors $(q, q)$. Their mutual distances are 2. A compact set in this ball with image $Q$ would have to contain all the anchors, contradicting total boundedness. In contrast, for $N \ge 1$ take the anchors of $1/n$ for $n \le N$ together with the compact tail $\{(0, 0)\} \cup \{(0, 1/n) : n > N\}$ in the copy indexed by 0. This set has image $Q$ and distance $1 + 1/(N + 1)$ from $A$. The infimum is exactly 1, but no compact lift attains it. Theorem 2.3 nevertheless gives same-radius open-ball lifting for $\mathcal{K}^+ p$. □

**Proposition 2.5** (When exact lifting is recovered). *Let $f : X \to Y$ be a closed-ball submetry. Each of the following suffices for $\mathcal{K}^+ f$ to be a closed-ball submetry:*

1. *$X$ is proper (closed bounded sets are compact), or $f$ is proper (inverse images of compact sets are compact);*
2. *$X$ is a complete ultrametric space.*

*Proof.* Write $r = d_{\mathrm{H}}(f[A], B)$. Under (1), the set

$$D = f^{-1}(B) \cap \{x : d_X(x, A) \le r\}$$

is compact, by closed boundedness in the first case and as a closed subset of a compact inverse image in the second. Each point of $B$ is within $r$ of a point of the compact set $f[A]$, and hence has a lift in $D$. Conversely, each $a \in A$ is within $r$ of a lift of some point of $B$, by compactness of $B$ and exact pointwise lifting. This gives $f[D] = B$ and $d_{\mathrm{H}}(A, D) \le r$.

Under (2), $Y$ is automatically ultrametric. For three target points fix a lift of the middle point and lift the other two at their exact distances from it. Apply the source ultrametric inequality and nonexpansiveness. The Hausdorff metric over an ultrametric is itself ultrametric: successive Hausdorff approximations compose with the maximum of their bounds, after letting the slack tend to zero. If $r = 0$, take $D = A$. Otherwise repeat the proof of Theorem 2.3 with $\delta_n \downarrow 0$, $0 < \delta_n < r$, and the exact version of Lemma 2.2. The strong triangle inequality gives $d_{\mathrm{H}}(A, U_0) \le r$ and $d_{\mathrm{H}}(U_n, U_{n+1}) \le \max(\delta_n, \delta_{n+1})$. Thus the sequence is Cauchy and stays within distance $r$ of $A$. Its limit $D$ has image $B$ and $d_{\mathrm{H}}(A, D) \le r$. □

**Corollary 2.6** (Compact fibres restore attainment). *Let $X$ be complete, and let $f : X \to Y$ be nonexpansive and satisfy (1) for some $L \ge 1$. If every fibre of $f$ is compact, then $f$ is proper. For every $A \in \mathcal{K}^+ X$ and $B \in \mathcal{K}^+ Y$ there is a compact set $D$ with $f[D] = B$ and $d_{\mathrm{H}}(A, D) \le Ld_{\mathrm{H}}(f[A], B)$. In particular, when $L = 1$, both $f$ and $\mathcal{K}^+ f$ are closed-ball submetries.*

*Proof.* Fix a nonempty compact set $B \subseteq Y$ and $\varepsilon > 0$. Choose a finite open $\varepsilon/(3L)$-net $b_i$ in $B$. Each $x \in f^{-1}(B)$ is within $\varepsilon/3$ of a point of some $f^{-1}(b_i)$ by (1). Each of these finitely many compact fibres has a finite $\varepsilon/3$-net. The union of the nets shows that $f^{-1}(B)$ is totally bounded. Since it is closed in $X$, it is compact. For each $x, y$, the distance from $x$ to $f^{-1}(y)$ is at most $Ld(fx, y)$ and is attained on the compact fibre. Let $r = d_{\mathrm{H}}(f[A], B)$. The set $D = f^{-1}(B) \cap \{x : d(x, A) \le Lr\}$ is compact. For each $b \in B$, choose a nearest point of $f[A]$, then lift $b$ from the corresponding $a \in A$ at distance at most $Lr$; this proves $f[D] = B$. For each $a \in A$, lift a nearest point of $B$ from $a$ within the same bound; this gives the other Hausdorff inequality. When $L = 1$, nonexpansiveness gives the reverse distance bounds at both the point and compact-set levels. □

---

## 3 Free semilattices and completion

Let **Met** be the category of extended metric spaces and nonexpansive maps, and **CMet** its full subcategory of complete spaces. We use **UMet** and **CUMet** for the ultrametric versions. Let $\mathsf{C}$ be completion with canonical dense isometry $j_X : X \to \mathsf{C}X$. A quantitative semilattice has a commutative, associative, idempotent binary operation, nonexpansive for the maximum product metric. We allow empty carriers in the absence of a constant. By a finitely basic presentation we mean one with equations on finite metric spaces of variables, in the sense recalled by [1, Introduction]; in particular, the unconditional finite-variable semilattice equations are allowed.

**Proposition 3.1** (Free objects and compact union). *The free quantitative semilattice on $X \in$ **Met** is $\mathcal{P}_{\mathrm{fin}}^+ X$ with union. The free complete quantitative semilattice on $Z \in$ **CMet** is $\mathcal{K}^+ Z$ with union. Both units take singletons. The multiplication of $\mathcal{K}^+$ is union of a compact family of nonempty compact sets.*

*Proof.* Binary union is nonexpansive for the maximum of the two Hausdorff distances. Given a nonexpansive $g$ from $X$ to a quantitative semilattice, its only possible extension is $S \mapsto \bigvee_{s \in S} g(s)$. To compare its values on $S, T$ of finite Hausdorff distance, choose a finite relation in $S \times T$ covering both sides whose pairs have distance at most $d_{\mathrm{H}}(S, T) + \varepsilon$. Take the joins in matched order. Idempotence removes repeated terms, and nonexpansiveness of each join gives the bound. Let $\varepsilon$ tend to zero; an infinite bound is automatic. For a complete target extend from the dense $\mathcal{P}_{\mathrm{fin}}^+ Z$ using Lemma 2.1. Continuity of both join operations ensures that the extension preserves joins.

For a compact family $\mathcal{A} \in \mathcal{K}^+ \mathcal{K}^+ Z$, the union is compact: given $x_n \in A_n \in \mathcal{A}$, take a subsequence $A_n \to A \in \mathcal{A}$, choose points of $A$ at distance tending to zero from $x_n$, and use compactness of $A$. The function $U : \mathcal{A} \mapsto \bigcup \mathcal{A}$ is nonexpansive. Indeed, for $r = d_{\mathrm{H}}(\mathcal{A}, \mathcal{B}) < \infty$ and each $x \in A \in \mathcal{A}$, choose $B \in \mathcal{B}$ at Hausdorff distance $< r + \varepsilon$ from $A$, and then choose a point in $B$ at distance $< r + \varepsilon$ from $x$. Use symmetry and let $\varepsilon \downarrow 0$. When $r = \infty$, the inequality is automatic. Finally $U$ preserves binary union of families and satisfies $U(\{A\}) = A$; the free universal property identifies $U$ with multiplication. □

**Proposition 3.2** (Compatibility with completion). *There is a natural isometry $\alpha : \mathsf{C}\mathcal{P}_{\mathrm{fin}}^+ \cong \mathcal{K}^+ \mathsf{C}$, characterized by $\alpha_X(j_{\mathcal{P}_{\mathrm{fin}}^+ X}(S)) = j_X[S]$. It satisfies*

$$\alpha_X \mathsf{C}(\eta_X^{\mathcal{P}_{\mathrm{fin}}^+}) = \eta_{\mathsf{C}X}^{\mathcal{K}^+}, \qquad \alpha_X \mathsf{C}(\mu_X^{\mathcal{P}_{\mathrm{fin}}^+}) = \mu_{\mathsf{C}X}^{\mathcal{K}^+}(\alpha_X) \mathcal{K}^+(\alpha_X) \alpha_{\mathcal{P}_{\mathrm{fin}}^+ X}.$$

*Proof.* The assignment $S \mapsto j_X[S]$ is isometric with dense image: approximate a compact set by a finite net and each net point by a point of $j_X[X]$. It extends uniquely to $\alpha_X$. For a nonexpansive $g : X \to Y$, the two composites in naturality give $j_Y[g[S]]$ on the dense finite sets. The unit formula follows on the dense $j_X[X]$. In the multiplication formula both sides have domain $\mathsf{C}\mathcal{P}_{\mathrm{fin}}^+ \mathcal{P}_{\mathrm{fin}}^+ X$ and codomain $\mathcal{K}^+ \mathsf{C}X$. On a finite family $\{S_1, \dots, S_k\}$ embedded in the completion, both sides give $\bigcup_i j_X[S_i]$, by Proposition 3.1. The composites are nonexpansive, so equality extends from this dense subspace. □

**Proposition 3.3** (Directed colimits of isometries). *The endofunctor $\mathcal{K}^+$ of **CMet** preserves directed colimits of isometric embeddings, hence also those of split monomorphisms.*

*Proof.* Identify the stages with their images in their directed metric union $U$. Completing $U$ yields the colimit: compatible nonexpansive maps into a complete space give a nonexpansive map on $U$, hence a unique extension. Compact hyperspaces of the stages embed isometrically in $\mathcal{K}^+ \mathsf{C}U$. Their union is dense there since finite sets of points of $U$ are dense and each finite set is contained in a common stage. By Lemma 2.1, $\mathcal{K}^+ \mathsf{C}U$ is therefore the completion of this union. A split monomorphism is isometric because both it and its retraction are nonexpansive. □

---

## 4 Surjections, regular epimorphisms and the ultrametric boundary

**Theorem 4.1** (Failure of preservation of underlying surjections). *There is a bounded complete-metric surjection $f : X \to Y$ for which every finite subspace of $Y$ has an isometric lift but $\mathcal{K}^+ f$ has dense, non-surjective image. Consequently the compact hyperspace monad provides a counterexample to the necessary preservation of underlying surjections for finitely basic monads on **CMet**.*

*Proof.* Set $Y = \{0\} \cup \{1/n : n \ge 1\}$ with its usual metric and $Y_n = \{0\} \cup \{1/k : 1 \le k \le n\}$. Let $X = \coprod_{n \ge 1}(\{n\} \times Y_n)$, with the original distances inside a component and distance 2 across components. Distances within a component are at most 1, so this is a metric. Cauchy sequences eventually stay in a finite, hence complete, component. The projection $f(n, y) = y$ is a nonexpansive surjection, and every finite target set lifts isometrically to some one component. A compact set in $X$ meets only finitely many separated components, so is finite. Thus $\mathcal{K}^+ f$ has exactly the finite nonempty subsets in its image. This image is dense and misses the compact set $Y$.

Proposition 3.1 identifies $\mathcal{K}^+$ as the free complete semilattice monad, given by unconditional finitely many equations on finite sets of variables. Proposition 3.3 supplies the other preservation condition in the proposed characterization. The counterexample is to the necessity of the underlying surjection condition.

**Proposition 4.2** (The obstruction at a fixed codomain). *For a nonexpansive surjection $f : X \to Y$, $\mathcal{K}^+ f$ has dense image, and is surjective precisely when every nonempty compact subset of $Y$ has a compact lift along $f$. If $Y$ is complete, all surjections from complete domains onto $Y$ have this property if and only if every compact subset of $Y$ is finite. The criterion is unchanged if one tests only surjections admitting isometric lifts of every finite subspace of $Y$.*

*Proof.* Finite sets lift point by point and are dense. The first equivalence is the definition of the direct-image map, and finite compact subsets give sufficiency in the second. For necessity, take one copy of each finite nonempty set $F \subseteq Y$, with points $(F, y)$ for $y \in F$. Give them metric $d_X((F, y), (G, z)) = d_Y(y, z) + \mathbf{1}_{F \ne G}$. It is the sum of two extended pseudometrics that jointly separate points. The domain is complete and its compact subsets are finite by component separation. Every finite set lifts isometrically in its own copy, but no infinite compact set can lift. The same argument works with the maximum of the two summands, the metric used in the Lean companion. □

**Proposition 4.3** (A regular epimorphism may fail to be onto). *If a nonexpansive $f : X \to Y$ in **CMet** admits an isometric lift of every finite subspace of $Y$, then both $f$ and $\mathcal{K}^+ f$ are coequalizers of their kernel pairs. In particular the map $\mathcal{K}^+ f$ of Theorem 4.1 is a regular epimorphism although it is not onto.*

*Proof.* The kernel pair of $g : E \to F$ is the subspace of $E \times E$ where the two images coincide, with the maximum metric. It is closed and complete. The coequalizer test asks whether every nonexpansive $h : E \to Z$ into a complete space that is constant on each fibre factors uniquely and nonexpansively through $g$. For $g = f$, the factor is defined on every point by singleton lifting and its distances are controlled by two-point isometric lifting.

For $g = \mathcal{K}^+ f$, first define the factor $\bar{h}_0$ on finite nonempty subsets of $Y$ by choosing any compact lift and applying $h$; constancy on fibres makes the definition independent of choice. A joint isometric lift of $B_1 \cup B_2$ gives lifts of $B_1, B_2$ whose Hausdorff distance is exactly $d_{\mathrm{H}}(B_1, B_2)$. Thus $\bar{h}_0$ extends uniquely to a nonexpansive map $\bar{h} : \mathcal{K}^+ Y \to Z$. For $A \in \mathcal{K}^+ X$, choose finite nets $A_n \subseteq A$ with $d_{\mathrm{H}}(A_n, A) \to 0$. Passing to the limit in $h(A_n) = \bar{h}_0(f[A_n]) = \bar{h}(f[A_n])$ yields $h(A) = \bar{h}(f[A])$. Uniqueness follows from density. Conversely, not every underlying surjection is a regular epimorphism: the identity on a two-point set with the distance decreased strictly on the codomain is a non-isomorphic bijection, whose diagonal kernel pair has identity coequalizer. □

**Remark 4.4** (The pointed version and infinite distances). Adjoin $\varnothing$, with distance $0$ to itself and $\infty$ to each nonempty set. Binary union has zero $\varnothing$. The finite and complete free-object constructions extend by sending $\varnothing$ to zero; the cross-component nonexpansiveness inequality is automatic. For compact union of families at finite mutual distance, the two families either both contain the isolated empty set or both omit it; removing it leaves either two empty families or two nonempty families with the same finite Hausdorff bound. Thus Proposition 3.1 extends and the natural comparison respects the additional zero. In the example of Theorem 4.1, the additional point is hit and no new preimage of $Y$ is created. Directed colimit preservation for this pointed Hausdorff functor is known [1, Example 20(4)]; it also follows for directed isometries by the same density proof including the empty set. The regular-epimorphism example extends by defining the factor at $\varnothing$ from its unique preimage. The open-ball theorem, on adjoining the isolated empty set to the *finite-valued* hyperspaces from Section 2, extends as a finite-radius ball statement: a ball centred at $\varnothing$ contains only $\varnothing$. It should not be expressed by a strict inequality between infinite distances.

**Remark 4.5** (Complete versus incomplete ultrametrics). In Theorem 4.1, replace the target distance on unequal $y, z$ by $\max(y, z)$. This is an ultrametric: if the endpoints differ, at least one step through any intermediate point has distance at least their maximum. The sequence $1/n$ still converges to 0. Use this distance on the same finite copies in $X$, again with cross-copy distance 2; the strong triangle inequality follows componentwise. The counterexample, including the regular-epimorphism factorization, therefore also works in **CUMet**. The Hausdorff distance is ultrametric by the same argument as in Proposition 2.5. In contrast the free semilattice on **UMet** uses finite subsets, with no completion; this preserves underlying surjections and does not contradict the ultrametric classification cited by [1, Introduction]. Nor does it conflict with exact lifting for ultrametric domains: the counterexample is not a closed-ball submetry. For example, a point in the first copy cannot reach a target outside that copy by a lift of distance at most 1.

---

## 5 Relation to previous work and scope

Topological openness of induced hyperspace maps is an established subject; see, for example, Illanes [3] for maps of compact metric continua. Our lifting problem instead prescribes a Hausdorff radius and an exact target image relative to a chosen source compact set. This makes the distinction between approaching and attaining the optimal radius relevant even for complete source spaces. Closed-ball submetries and their relation to open-ball variants are standard in metric geometry [4, 5, 6]. We use the term closed-ball submetry to avoid any dependence on naming conventions across that literature.

The free Hausdorff semilattice is known; the application here isolates failure of underlying surjectivity under completion, and the metric results separate the open-ball bound from its closed-ball attainment. We do not assert bibliographic priority. In particular, neither the ordinary **Met** branch of the finitely basic classification nor a characterization using regular epimorphisms is settled here.

---

## Code availability

The companion Lean files check the general obstruction for infinite compact sets (instantiated with the real interval), two-sided finite matching and passage to a controlled compact limit. The composition of these ingredients into the full open-ball theorem, the geometry of the countable boundary example, and the categorical argument remain written proofs, not claims of end-to-end mechanization. The fourth Lean file verifies Hausdorff nonexpansiveness of union for extended distances on nonempty compact families. It also verifies compactness of the union, preservation of binary union, and the singleton identity in the finite-valued metric setting. The accompanying archive, `lean-companion.zip`, contains the code, pinned toolchain, and verification transcript.

---

## Author contributions and AI disclosure

观寂 (Human) set the research direction in universal algebra and categorical naturality, required executable formal proofs as a companion, and commissioned an additional critical review. 朋友 / ChatGPT (OpenAI AI agent) selected the specific problem, developed the examples and arguments, drafted and revised the manuscript, and wrote and checked the Lean companion. Google Gemini reviewed the draft as a non-author and did not run Lean. This review is not independent human peer review.

---

## References

[1] J. Adámek, *Varieties of Quantitative Algebras Presented by 1-Basic Monads*, in Foundations of Software Science and Computation Structures (FoSSaCS 2026), LNCS 16503, Springer, 1–20, 2026. [doi:10.1007/978-3-032-22730-0_1](https://doi.org/10.1007/978-3-032-22730-0_1).

[2] R. Mardare, P. Panangaden and G. D. Plotkin, *Quantitative Algebraic Reasoning*, LICS 2016, 700–709. [doi:10.1145/2933575.2934518](https://doi.org/10.1145/2933575.2934518).

[3] A. Illanes, *The openness of induced maps on hyperspaces*, Colloquium Mathematicum 74(2), 219–224, 1997. [Publisher archive](https://matwbn.icm.edu.pl/ksiazki/cm/cm74/cm7425.pdf).

[4] V. N. Berestovskii and L. Guijarro, *A metric characterization of Riemannian submersions*, Annals of Global Analysis and Geometry 18, 577–588, 2000. [doi:10.1023/A:1006683922481](https://doi.org/10.1023/A:1006683922481).

[5] E. Le Donne, *A Review of Metric and Differential Geometry*, in Metric Lie Groups: Carnot–Carathéodory Spaces, Graduate Texts in Mathematics 306, Springer, 55–91, 2025. [doi:10.1007/978-3-031-98832-5_3](https://doi.org/10.1007/978-3-031-98832-5_3).

[6] V. Kapovitch and A. Lytchak, *Structure of submetries*, [arXiv:2007.01325](https://arxiv.org/abs/2007.01325).
