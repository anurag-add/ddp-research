# CFR, SPNE, and the Security Game Research Roadmap

---

## Part 1: Does CFR Give SPNE or Just NE?

### Short answer

**CFR gives a Nash Equilibrium (NE) of the full extensive-form game. It does *not* guarantee a Subgame Perfect Nash Equilibrium (SPNE).**

---

### What CFR actually computes

CFR is a *regret-minimization* algorithm that operates over the whole game tree simultaneously. At convergence (as iterations → ∞) the **average strategy profile** achieves vanishing exploitability — meaning no player can gain more than ε by deviating. This is precisely the definition of an ε-Nash Equilibrium of the whole game.

The key point: CFR accumulates regret at every *information set*, not at every subgame. It has no explicit backward pass that enforces credibility of threats at off-path subgames.

---

### What SPNE adds

A SPNE requires that the strategy profile restricted to *every subgame* (every node that is the sole member of its information set, and the tree hanging below it) also forms a Nash Equilibrium of that subgame alone.

In plain terms: a player's threats must be credible even at parts of the game that are never reached in equilibrium.

**Example with your games.** Consider `mutual_destruction`: backward induction finds RED always launches (dominant per-round strategy). CFR may find the same, but it could also converge to a profile where BLUE holds because RED has threatened to launch — even if that threat is irrational off-path. CFR will not detect the irrationality of the threat; SPNE will eliminate it.

---

### When do they coincide?

| Game structure | CFR gives SPNE? |
|---|---|
| Perfect-information extensive-form game | **Yes** — unique NE = SPNE (Zermelo) |
| IIEFG with a single simultaneous stage | **Yes** — single stage, so NE = SPNE trivially |
| **Multi-round simultaneous-move game, perfect state revelation between rounds** | **Only if** the NE found happens to satisfy subgame perfection (not guaranteed) |
| IIEFG where information sets span multiple subgame boundaries | **No** — classical SPNE isn't even well-defined; NE is the correct concept |

Your current pipeline corresponds to row 3. CFR solves the whole IIEFG tree and finds a NE; backward induction (`backward_induction_spne.py`) finds the SPNE.

---

### Practical interpretation of the CFR output

```
Infoset         Strategy
i1_1_           0.0, 1.0          ← round 1 (only one initial state)
i1_2_HHS3       0.5, 0.5          ← round 2, having observed [P1=H, P2=H → S3]
i1_2_L1HS3      0.0, 1.0          ← round 2, having observed [P1=L1, P2=H → S3]
```

Each row is Player 1's *mixed* strategy at a specific observable history (information set). The infoset name encodes:

```
i{player}_{round}_{P1-action-abbrev}{P2-action-abbrev}{resulting-state}|{same for prior round}|...
```

**What the 0.5/0.5 rows mean.** These are *off-equilibrium-path* information sets — histories that are reached with zero probability under the equilibrium strategy. CFR is free to place any distribution there; it doesn't affect the equilibrium payoff. This is precisely where SPNE and NE can differ: SPNE forces rational play even at unreached nodes.

**What the SPNE output means.** The SPNE table (from `backward_induction_spne.py`) is indexed purely by *(state, round)* — not by action history — because with perfect inter-round state revelation, the state is all that matters for optimal future play. The table is therefore much smaller and each strategy is uniquely determined by backward induction.

---

## Part 2: The Backward Induction SPNE Solver

### Algorithm

```
for round = max_rounds down to 1:
    for each reachable state s at this round:
        build payoff matrix M[i,j] where:
            M[i,j] = Σ_{s'} P(s'|s,a_i,a_j) · V(s', round+1)
        find NE of M  (LP for zero-sum; support enumeration for general-sum)
        record strategy(s, round) = NE mixed strategy
        record V(s, round) = NE equilibrium value
```

Terminal conditions:
- If `s` is a terminal state → `V(s, ·) = terminal_utility(s)`
- If `round > max_rounds` → `V(s, ·) = terminal_utility(s)` (game ends)

### Usage

```bash
python backward_induction_spne.py  json_files/asymmetric_advantage.json
# outputs to strategies/asymmetric_advantage_spne_1.csv  and  _2.csv

python backward_induction_spne.py  json_files/my_game.json  strategies/my_prefix
# custom output prefix
```

### Output format

```csv
Infoset,Strategy,Actions
i1_1_S5,0.27027027,0.00000000,0.72972973,HOLD|LAUNCH_1|LAUNCH_2
i1_2_S3,1.00000000,0.00000000,HOLD|LAUNCH_1
i1_2_S5,0.26666667,0.00000000,0.73333333,HOLD|LAUNCH_1|LAUNCH_2
```

The `Infoset` column mirrors the CFR naming convention (`i{player}_{round}_{state}`).  
The `Actions` column lists action names so probabilities are unambiguous.

### Structural difference vs. CFR output

| Property | CFR output | SPNE (backward induction) |
|---|---|---|
| Strategy indexed by | full observable history | (state, round) only |
| Off-equilibrium strategies | arbitrary (e.g. 0.5/0.5) | forced to be NE in every subgame |
| Solution concept | ε-NE of full game | exact SPNE |
| Number of rows in CSV | exponential in rounds × actions | linear in reachable states × rounds |
| Requires full tree pass | yes (many iterations) | one backward pass |

---

## Part 3: Long-Term Research Roadmap

---

### Item 1 — Perfect-information repeated simultaneous-move game (SPNE in reasonable time)

**Setup:** After every round, the full action pair *(a₁, a₂)* is revealed (not just the resulting state). This is a *perfect-monitoring* repeated game. The state transition is still stochastic.

**Can SPNE be found?**  
Yes — and the current `backward_induction_spne.py` already handles this. The SPNE strategy is Markovian in the state: play the per-round stage-game NE at every reachable (state, round). Perfect information of *past actions* doesn't change this because the only payoff-relevant state variable is the current aircraft count; past actions carry no additional value in a Markovian world.

If you wanted to support *history-dependent* (non-Markovian) strategies — e.g., punishment strategies in an infinitely-repeated game — that would require a different formulation (folk-theorem territory).

**Scaling and GPU acceleration:**  
The backward induction computation is embarrassingly parallel across states at each round. The bottleneck is the LP solve (O(m³n) per state per round for simplex). For large action spaces this can be parallelized:

- **Near term:** `concurrent.futures.ProcessPoolExecutor` across states within each round (pure Python, multi-core CPU).
- **Medium term:** Batch LP solves using `cuPy` + GPU-accelerated linear algebra, or `GLPK`/`HiGHS` with multiple solver threads.
- **Long term:** The LP for zero-sum games is equivalent to a matrix game solve which is a matrix inversion problem — amenable to GPU-native batched solvers (e.g., `torch.linalg.solve`).

A concrete plan for parallelization:

```python
# Per-round parallel solve (drop-in for the current backward_induction loop)
from concurrent.futures import ProcessPoolExecutor

with ProcessPoolExecutor() as pool:
    futures = {state: pool.submit(solve_stage_game, state, rnd, continuation_vals)
               for state in reachable_states[rnd]}
    results = {state: f.result() for state, f in futures.items()}
```

---

### Item 2 — Imperfect-information repeated game (NE via CFR, subgame perfection unclear)

**Setup:** After each round, players do NOT observe the full result — there is a partial signal. Multiple post-round states fall under a common information set for one or both players. This is already within the IIEFG framework, so CFR applies directly with your current pipeline.

**What does subgame perfection mean here?**  
This is an open and subtle question. The standard definition of SPNE requires that every *proper subgame* has a NE as its induced strategy profile. In an IIEFG, proper subgames only exist at nodes where an entire information set forms the root — i.e., the information partition must be consistent with the subtree boundary. When information sets cross subgame boundaries (which they will if a player cannot distinguish states from different "histories of play"), there are no proper subgames below the root.

The appropriate solution concepts in this setting are:

| Concept | Description |
|---|---|
| **Sequential Equilibrium** (Kreps & Wilson 1982) | NE + consistency of off-path beliefs; the IIEFG analogue of SPNE |
| **Perfect Bayesian Equilibrium (PBE)** | Similar; specifies beliefs at every information set and requires sequential rationality given those beliefs |
| **Trembling-hand perfect NE** | Rules out weakly dominated strategies; a subset of NE |

CFR's average-iterate strategy converges to a NE. Whether it converges to a Sequential Equilibrium depends on the belief update rule — standard CFR does not guarantee this. Extensions like **Outcome Sampling MCCFR** with appropriate belief tracking can approach Sequential Equilibrium.

**Practical recommendation:** For the imperfect-information repeated game, NE (via CFR) is likely the correct solution concept to implement. Sequential Equilibrium adds belief consistency constraints that are hard to enforce computationally and may not have physical meaning in a security game where "beliefs" are about an adversary's actions, not nature's moves.

---

### Item 3 — Bayesian imperfect-information game (uncertain starting state)

**Setup:** Neither player knows the initial resource allocation with certainty. Both have a *prior distribution* over possible initial states. This is a **Bayesian Game** (Harsanyi 1967).

**Key requirement: Common prior assumption**  
Bayesian games require both players to share a common prior over the type space. If BLUE and RED have independent private priors that are not derived from the same distribution, the framework breaks down. This assumption needs to be validated against the physical security scenario.

**Representation options:**

1. **Nature moves first (chance node at root):** Add a chance node at the root of the game tree that selects the initial state according to the common prior. The existing IIEFG framework and CFR pipeline can handle this without modification — it's just a larger tree with a probabilistic root.

2. **Harsanyi type-based formulation:** Model each player's private information as their "type" and define a joint type distribution. Convert to a Bayesian extensive-form game with types revealed only to each player. This is more expressive but significantly complicates the information set structure.

**Literature to survey:**

- Harsanyi (1967): "Games with incomplete information played by Bayesian players" — the foundational paper.
- Mertens & Zamir (1985): Universal type spaces for infinite type hierarchies.
- For security games specifically: Tambe (2011) "Security and Game Theory" covers Bayesian Stackelberg games relevant to defender-attacker settings.
- Fudenberg & Tirole (1991) Chapter 6: Perfect Bayesian Equilibrium in extensive-form games.
- For computational approaches: Koller, Megiddo & von Stengel (1994) cover LP-based solvers for Bayesian extensive-form games.

**Challenges specific to the air combat setting:**

- The prior over initial states (e.g., RED's aircraft count) may not be common knowledge — both sides may use classified intelligence, leading to asymmetric beliefs.
- If the prior is not common, the Bayesian framework is ill-defined. One approach is to model this as a *robust* game where each player optimizes against the worst-case belief within some ambiguity set (robust/distributionally-robust game theory).
- Dynamic belief updating (Bayesian updating as rounds progress and partial signals are received) couples Items 2 and 3 into a **Partially Observable Stochastic Game (POSG)** — a significantly harder problem class.

---

### Summary roadmap

```
Current pipeline (CFR on IIEFG)
         │
         ├─── backward_induction_spne.py     [DONE: perfect info between rounds]
         │
         ├─── Item 1: parallel SPNE solver   [Near-term, CPU parallel → GPU]
         │       Parallelise LP solves across states per round
         │
         ├─── Item 2: imperfect-info repeated [Medium-term, use CFR as-is]
         │       NE is appropriate; Sequential Equilibrium is the SPNE analogue
         │       Belief tracking needed for SE; hard but theoretically clean
         │
         └─── Item 3: Bayesian game          [Long-term, literature survey first]
                 Add chance node at root for common prior
                 Harsanyi type-based formulation for asymmetric beliefs
                 Escalates to POSG if beliefs are updated dynamically
```
