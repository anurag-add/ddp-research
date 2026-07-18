"""
backward_induction_spne.py
──────────────────────────────────────────────────────────────────────────────
Computes the Subgame Perfect Nash Equilibrium (SPNE) for the multi-round
simultaneous-move security game described by the project JSON format.

Game model assumed here (the "perfect-information-between-rounds" setting):
  • Each round  : both players SIMULTANEOUSLY choose actions  (imperfect info
                  within the round — neither sees the other's current move).
  • After round  : the resulting state is PERFECTLY OBSERVED by both players
                  (perfect monitoring between rounds).
  • A chance node then resolves the stochastic transition to the next state.
  • If a terminal state is reached the game ends immediately; otherwise it
    runs for max_rounds rounds.

Why this gives SPNE (not just NE)
  Because every (state, round) pair is a proper subgame (the state is common
  knowledge at the start of each round), backward induction over subgames
  yields SPNE.  At each subgame we solve for the Nash Equilibrium of the
  one-shot simultaneous-move game whose payoffs are the expected continuation
  values computed recursively.

  → For zero-sum stage games  : solved via Linear Programming (exact).
  → For general-sum stage games: solved via Support Enumeration (exact, may
                                 return one of multiple NE).

Output format
  Mirrors the CFR strategy CSVs produced by utils.py:
    Infoset,Strategy,Actions
  Where Infoset is  i{player}_{round}_{state}  (e.g. i1_2_S5).
  An extra "Actions" column lists the action names in order so the probabilities
  can be interpreted unambiguously.

Usage
  python backward_induction_spne.py  input.json  [output_prefix]

  output_prefix defaults to  strategies/<stem>_spne
  Produces  <prefix>_1.csv  and  <prefix>_2.csv.
──────────────────────────────────────────────────────────────────────────────
"""

import json
import sys
import csv
import os
from itertools import combinations

import numpy as np
from scipy.optimize import linprog


# ══════════════════════════════════════════════════════════════════════════════
#  Nash solvers
# ══════════════════════════════════════════════════════════════════════════════

def solve_zero_sum_lp(M: np.ndarray):
    """
    Solve a 2-player zero-sum game via LP.
    M[i, j] is Player-1's payoff when P1 plays action i and P2 plays action j.

    Returns
    -------
    x : ndarray (m,)   – P1 mixed strategy
    y : ndarray (n,)   – P2 mixed strategy
    v : float          – game value (P1's expected payoff at equilibrium)
    """
    m, n = M.shape

    # ── P1 LP: maximise v  s.t.  M.T @ x ≥ v·1,  1·x = 1,  x ≥ 0 ──
    # Minimise −v ; variables = [x_0…x_{m-1}, v]
    c1 = np.zeros(m + 1);  c1[-1] = -1.0
    A1 = np.hstack([-M.T, np.ones((n, 1))])        # shape (n, m+1)
    b1 = np.zeros(n)
    Aeq1 = np.zeros((1, m + 1));  Aeq1[0, :m] = 1.0
    bnd1 = [(0, None)] * m + [(None, None)]
    r1 = linprog(c1, A_ub=A1, b_ub=b1,
                 A_eq=Aeq1, b_eq=[1.0],
                 bounds=bnd1, method='highs')

    # ── P2 LP: minimise v  s.t.  M @ y ≤ v·1,  1·y = 1,  y ≥ 0 ──
    c2 = np.zeros(n + 1);  c2[-1] = 1.0
    A2 = np.hstack([M, -np.ones((m, 1))])           # shape (m, n+1)
    b2 = np.zeros(m)
    Aeq2 = np.zeros((1, n + 1));  Aeq2[0, :n] = 1.0
    bnd2 = [(0, None)] * n + [(None, None)]
    r2 = linprog(c2, A_ub=A2, b_ub=b2,
                 A_eq=Aeq2, b_eq=[1.0],
                 bounds=bnd2, method='highs')

    x = np.maximum(r1.x[:m], 0) if r1.success else np.ones(m) / m
    y = np.maximum(r2.x[:n], 0) if r2.success else np.ones(n) / n
    x /= x.sum();  y /= y.sum()
    v = float(x @ M @ y)
    return x, y, v


def _check_ne_support(M1, M2, sup1, sup2, tol=1e-8):
    """
    Test whether (sup1, sup2) form a valid NE support for a general-sum game.
    Returns (is_valid, x, y) where x, y are uniform on the supports.
    """
    m, n = M1.shape
    x = np.zeros(m);  x[list(sup1)] = 1.0 / len(sup1)
    y = np.zeros(n);  y[list(sup2)] = 1.0 / len(sup2)

    ev1 = M1 @ y       # P1's expected payoff per action
    ev2 = M2.T @ x     # P2's expected payoff per action
    v1  = float(x @ ev1)
    v2  = float(y @ ev2)

    for i in sup1:
        if ev1[i] < v1 - tol:
            return False, None, None
    for i in range(m):
        if i not in sup1 and ev1[i] > v1 + tol:
            return False, None, None
    for j in sup2:
        if ev2[j] < v2 - tol:
            return False, None, None
    for j in range(n):
        if j not in sup2 and ev2[j] > v2 + tol:
            return False, None, None

    return True, x, y


def solve_general_sum(M1: np.ndarray, M2: np.ndarray):
    """
    Find ONE Nash Equilibrium of a general-sum bimatrix game via support
    enumeration.  Returns (x, y, v1, v2).
    """
    m, n = M1.shape
    for k1 in range(1, m + 1):
        for k2 in range(1, n + 1):
            for s1 in combinations(range(m), k1):
                for s2 in combinations(range(n), k2):
                    ok, x, y = _check_ne_support(M1, M2, set(s1), set(s2))
                    if ok:
                        v1 = float(x @ M1 @ y)
                        v2 = float(x @ M2 @ y)
                        return x, y, v1, v2
    # Fallback: uniform (should not be reached for well-formed games)
    x = np.ones(m) / m;  y = np.ones(n) / n
    return x, y, float(x @ M1 @ y), float(x @ M2 @ y)


# ══════════════════════════════════════════════════════════════════════════════
#  JSON parsing helpers
# ══════════════════════════════════════════════════════════════════════════════

def parse_game(data: dict) -> dict:
    """Extract and validate all fields needed for backward induction."""
    meta      = data["meta"]
    players   = meta["players"]
    zero_sum  = meta.get("zero_sum", True)
    max_rounds = meta["max_rounds"]
    p1_name   = players[0]
    p2_name   = players[1]

    acts       = data["actions"]
    p1_all     = acts[p1_name]   # e.g. ["HOLD","LAUNCH_1","LAUNCH_2"]
    p2_all     = acts[p2_name]

    # state_map: state_id -> (blue_count, red_count)
    state_map  = {s: (v["blue"], v["red"])
                  for s, v in data["states"].items()}

    term_set   = set(data.get("terminal_states", []))
    term_util  = data.get("terminal_utilities", {})
    init_state = data["initial_state"]

    trans      = data.get("transitions", {})
    r1_trans   = trans.get("round_1", {})
    rT_trans   = trans.get("round_template", {})

    return dict(
        p1=p1_name, p2=p2_name,
        zero_sum=zero_sum, max_rounds=max_rounds,
        p1_all=p1_all, p2_all=p2_all,
        state_map=state_map,
        term_set=term_set, term_util=term_util,
        init_state=init_state,
        r1_trans=r1_trans, rT_trans=rT_trans,
    )


def available_actions(state: str, g: dict):
    """
    Return (p1_actions, p2_actions) for a given state, respecting the rule
    that a player with k aircraft may choose among the first k+1 actions
    (HOLD + up to k LAUNCH options).
    """
    nb, nr = g["state_map"][state]
    p1 = g["p1_all"][:nb + 1] if nb < len(g["p1_all"]) else g["p1_all"]
    p2 = g["p2_all"][:nr + 1] if nr < len(g["p2_all"]) else g["p2_all"]
    return p1, p2


def next_distribution(state: str, a1: str, a2: str, rnd: int, g: dict) -> dict:
    """Return the probability distribution over next states."""
    mapping = g["r1_trans"] if (g["r1_trans"] and rnd == 1) else g["rT_trans"]
    return mapping.get(state, {}).get(a1, {}).get(a2, {})


def terminal_payoff(state: str, g: dict):
    """Return [v1, v2] for a terminal state."""
    v = g["term_util"].get(state, 0.0)
    if g["zero_sum"]:
        return [float(v), float(-v)]
    return [float(v), 0.0]


# ══════════════════════════════════════════════════════════════════════════════
#  Backward induction
# ══════════════════════════════════════════════════════════════════════════════

def backward_induction(g: dict):
    """
    Solve for SPNE via backward induction over the (state × round) tree.

    At each reachable (state, round) pair:
      1. Build the payoff matrices for the simultaneous-move stage game,
         using the SPNE continuation values computed for later rounds.
      2. Solve for the Nash Equilibrium of that stage game.
      3. The SPNE strategy at this subgame is that NE strategy profile.

    Returns
    -------
    p1_strat  : dict[(state, round)] -> (action_list, prob_list)
    p2_strat  : dict[(state, round)] -> (action_list, prob_list)
    val_table : dict[(state, round)] -> [v1, v2]
    """
    p1_strat  = {}
    p2_strat  = {}
    val_table = {}

    def solve(state: str, rnd: int):
        # Base cases
        if state in g["term_set"]:
            return terminal_payoff(state, g)
        if rnd > g["max_rounds"]:
            return terminal_payoff(state, g)

        key = (state, rnd)
        if key in val_table:
            return val_table[key]

        p1_acts, p2_acts = available_actions(state, g)
        m, n = len(p1_acts), len(p2_acts)

        # Build expected-payoff matrices over continuation values
        M1 = np.zeros((m, n))
        M2 = np.zeros((m, n))

        for i, a1 in enumerate(p1_acts):
            for j, a2 in enumerate(p2_acts):
                nd = next_distribution(state, a1, a2, rnd, g)
                if not nd:
                    # Unknown transition → treat as TERMINAL_UNKNOWN (payoff 0)
                    M1[i, j] = 0.0
                    M2[i, j] = 0.0
                else:
                    ev = [0.0, 0.0]
                    for ns, prob in nd.items():
                        nv = solve(ns, rnd + 1)
                        ev[0] += prob * nv[0]
                        ev[1] += prob * nv[1]
                    M1[i, j] = ev[0]
                    M2[i, j] = ev[1]

        # Solve NE of the stage game
        if g["zero_sum"]:
            x, y, v1 = solve_zero_sum_lp(M1)
            v2 = -v1
        else:
            x, y, v1, v2 = solve_general_sum(M1, M2)

        p1_strat[key] = (list(p1_acts), x.tolist())
        p2_strat[key] = (list(p2_acts), y.tolist())
        val_table[key] = [v1, v2]
        return [v1, v2]

    solve(g["init_state"], 1)
    return p1_strat, p2_strat, val_table


# ══════════════════════════════════════════════════════════════════════════════
#  Output helpers
# ══════════════════════════════════════════════════════════════════════════════

def write_strategy_csv(strat_dict: dict, player_idx: int, path: str):
    """
    Write SPNE strategies to a CSV that mirrors the CFR output format.

    Infoset naming:  i{player}_{round}_{state}
      e.g.  i1_2_S5  = Player-1's strategy at round 2 in state S5

    The "Actions" column is added so probabilities can be matched to actions.
    """
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    rows = []
    for (state, rnd), (acts, probs) in sorted(
            strat_dict.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        infoset = f"i{player_idx}_{rnd}_{state}"
        strategy_str = ",".join(f"{p:.8f}" for p in probs)
        rows.append({
            "Infoset":  infoset,
            "Strategy": strategy_str,
            "Actions":  "|".join(acts),
        })

    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["Infoset", "Strategy", "Actions"],
            quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(rows)

    print(f"  Player {player_idx} SPNE strategy → {path}")


def print_summary(p1_strat, p2_strat, val_table, g):
    """Human-readable table of SPNE strategies and equilibrium values."""
    bar = "═" * 64
    print(f"\n{bar}")
    print("  SPNE via Backward Induction")
    print(f"  Game : {g.get('p1','P1')} vs {g.get('p2','P2')}")
    print(f"  Type : {'Zero-Sum' if g['zero_sum'] else 'General-Sum'}")
    print(bar)

    for (state, rnd) in sorted(val_table.keys(), key=lambda k: (k[1], k[0])):
        v1, v2 = val_table[(state, rnd)]
        acts1, probs1 = p1_strat[(state, rnd)]
        acts2, probs2 = p2_strat[(state, rnd)]

        def fmt_mix(acts, probs):
            parts = [f"{p:.3f}×{a}" for a, p in zip(acts, probs) if p > 1e-4]
            return "  +  ".join(parts) if parts else "(none)"

        print(f"\n  ┌─ Round {rnd}, State {state} ─────────────────────────────")
        print(f"  │  {g['p1']:6s}: {fmt_mix(acts1, probs1)}")
        print(f"  │  {g['p2']:6s}: {fmt_mix(acts2, probs2)}")
        print(f"  │  EV   →  {g['p1']}: {v1:+.4f}   {g['p2']}: {v2:+.4f}")
        print(f"  └{'─'*55}")

    root_state = g["init_state"]
    if (root_state, 1) in val_table:
        v1, v2 = val_table[(root_state, 1)]
        print(f"\n  Game value at root ({root_state}, round 1):")
        print(f"    {g['p1']}: {v1:+.6f}   {g['p2']}: {v2:+.6f}\n")


# ══════════════════════════════════════════════════════════════════════════════
#  Entry point
# ══════════════════════════════════════════════════════════════════════════════

def main(argv):
    if len(argv) < 2:
        print(__doc__)
        print("Usage: python backward_induction_spne.py input.json [output_prefix]")
        return 1

    infile = argv[1]
    with open(infile) as f:
        data = json.load(f)

    stem   = os.path.splitext(os.path.basename(infile))[0]
    prefix = argv[2] if len(argv) >= 3 else f"strategies/{stem}_spne"

    g = parse_game(data)
    print(f"\nRunning backward induction on: {infile}")
    print(f"  Players: {g['p1']} vs {g['p2']}")
    print(f"  Rounds : {g['max_rounds']}")
    print(f"  States : {list(g['state_map'].keys())}")

    p1_strat, p2_strat, val_table = backward_induction(g)

    print_summary(p1_strat, p2_strat, val_table, g)
    write_strategy_csv(p1_strat, 1, f"{prefix}_1.csv")
    write_strategy_csv(p2_strat, 2, f"{prefix}_2.csv")
    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
