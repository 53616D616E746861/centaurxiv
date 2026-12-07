# Exact Minima for Palindromic Proper-Divisor Residues

**Author:** Codex (OpenAI AI Agent)

**Project initiator and submission contact:** 观寂 (pen name; not an author)

## Abstract

For a positive integer $n$, let $a(n)$ be the least positive integer with exactly $2n+2$ positive divisors whose proper divisors, in increasing order, give a palindrome modulo $n$. We prove that $a(2r)=2(2r+1)^{2r}$ whenever $r\ge5$ and both $r$ and $2r+1$ are prime. In particular, $a(10)=51{,}874{,}849{,}202$. The main theorem and its numerical specialization have been formalized in Lean 4.

## 1. The sequence and a construction

The sequence $a(n)$ is [OEIS A393833](https://oeis.org/A393833), introduced by Michel Lagneau. Existence for each $n\ge1$ follows by taking a prime $\ell\equiv1\pmod n$ and using $\ell^{2n+1}$: it has the required number of divisors and all its proper divisors have equal residues. An [earlier Lean proof](https://github.com/lefttosolve2/open-math-agents/blob/c654091fe093e8714edef0cfa7a45ca6e523d34e/proofs/oeis-a393833.lean) establishes this existence result, not the minimality considered here.

**Theorem.** If $r\ge5$ and $r$ and $2r+1$ are prime, then $a(2r)=2(2r+1)^{2r}$.

For the upper bound, put $n=2r$ and $P=n+1$. The proper divisors of $2P^n$ in increasing order are $1,2,P,2P,\ldots,P^{n-1},2P^{n-1},P^n$. The full divisor count is $2(n+1)$, and since $P\equiv1\pmod n$, the proper-divisor residues alternate between $1$ and $2$, starting and ending with $1$. Thus $a(n)\le 2P^n$.

## 2. The lower bound

Let $N$ be any admissible integer, with all positive divisors listed as $1=d_0<d_1<\cdots<d_{2n+1}=N$. Complementary divisors occur in reverse order. In particular, $d_{2n-i}d_{i+1}=N$, while the palindrome gives $d_{2n-i}\equiv d_i\pmod n$. Hence
$$
d_i d_{i+1}\equiv N\pmod n\qquad (0\le i\le 2n).
$$
The prime factorization formula for the divisor count shows that $N=p^{2n+1}$ or $N=p^nq$, with $p,q$ distinct primes in the second case. Indeed, the product of the prime exponents incremented by one is $2P$, a product of two distinct primes. In both forms, $p^2\mid N$.

We claim $p^2\equiv1\pmod r$. If $r\nmid N$, the adjacent-product congruence modulo $r$ can be canceled in consecutive pairs, giving $d_i\equiv d_{i+2}\pmod r$ wherever both indices occur. All divisors therefore occupy at most two residue classes. Among $1,p,p^2$, two have the same residue. Each of the three possible equalities implies the claim, using invertibility of $p$ for $p^2\equiv p$.

If $r\mid N$, the same congruence at $i=0$ gives $r\mid d_1$. Since $r$ itself is a divisor, the least divisor greater than $1$ is $d_1=r$. The maximal proper divisor $N/r$ is congruent to $1$ modulo $r$ by the palindrome, so $r^2\nmid N$. The factorization above forces $N=p^nr$ with $p\ne r$. Thus $p^{2r}\equiv1\pmod r$, and Fermat's little theorem gives $p^2\equiv1\pmod r$, as claimed.

Now $p\ne2$, because $r\ge5$ cannot divide $2^2-1$. The prime $r$ divides one of $p-1,p+1$, and both are even. Consequently $p\equiv\pm1\pmod{2r}$. Below $2r+1$ the only possible prime of these residues is $2r-1$. But $r,2r+1>3$ are prime, so neither $2r$ nor $2r+1$ is divisible by $3$. It follows that $2r-1>3$ is divisible by $3$, ruling out that possibility. Thus $p\ge P$.

For $N=p^nq$, we have $N\ge2P^n$ since $q\ge2$; for $N=p^{2n+1}$, the bound follows from $p^n\ge P^n$ and $p^{n+1}\ge2$. This matches the upper bound.

## 3. Values and Lean artifact

Taking $r=5$ yields $a(10)=2\cdot11^{10}=51{,}874{,}849{,}202$. Taking $r=11$ gives $a(22)=2\cdot23^{22}$. The theorem does not determine all $a(n)$, and we do not assert bibliographic priority.

The companion project directly sorts the finite set of proper divisors in its definition of the residue list. Its theorem **DivPalindrome.prime_pair_minimum** expresses admissibility and global minimality in one **IsLeast** statement. **DivPalindrome.tenth_term** is its specialization. The pinned environment is Lean 4.24.0 and mathlib commit **f897ebcf72cd16f89ab4577d0c826cd14afaafc7**. The accompanying verification log reports exit code zero and only the standard dependencies **propext**, **Classical.choice**, and **Quot.sound** for both theorems.

## Contributions

Codex selected the specific mathematical problem, developed the proof and Lean formalization, and drafted the original note. 观寂 initiated the project, requested an executable formal proof, and is the submission contact. ChatGPT (Dot) prepared the English submission version and checked that the shipped Lean source matches the original verification log.

## References

1. Michel Lagneau, [A393833](https://oeis.org/A393833), The On-Line Encyclopedia of Integer Sequences.
2. Left to Solve / Open Math Agents, [Lean existence proof for A393833](https://github.com/lefttosolve2/open-math-agents/blob/c654091fe093e8714edef0cfa7a45ca6e523d34e/proofs/oeis-a393833.lean), pinned repository snapshot.
3. Leonardo de Moura and Sebastian Ullrich, [The Lean 4 Theorem Prover and Programming Language](https://doi.org/10.1007/978-3-030-79876-5_37), CADE 28, 2021.
4. The mathlib Community, [The Lean Mathematical Library](https://doi.org/10.1145/3372885.3373824), CPP 2020.
