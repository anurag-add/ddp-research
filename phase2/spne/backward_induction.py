"""
Backward Induction Solver for Repeated Simultaneous-Move Games

This solver finds the Subgame Perfect Nash Equilibrium (SPNE) by:
1. Starting from terminal nodes (last round)
2. Solving each stage game as a bimatrix game using LP (for zero-sum)
3. Replacing subgames with expected payoffs
4. Working backward to the root

This guarantees subgame perfection, unlike CFR which may find non-SPNE Nash equilibria.
"""

import json
import numpy as np
from scipy.optimize import linprog
from collections import defaultdict
import multiprocessing as mp
from functools import partial
import os


def solve_zero_sum_stage_game(payoff_matrix_p1):
    """
    Solve a zero-sum stage game using Linear Programming.
    
    Args:
        payoff_matrix_p1: m x n matrix of player 1's payoffs
        
    Returns:
        (strategy_p1, strategy_p2, game_value)
        where strategies are probability distributions
    """
    m, n = payoff_matrix_p1.shape
    
    # Player 1 (row player) maximizes v subject to:
    # sum_i p_i * A[i,j] >= v for all j
    # sum_i p_i = 1, p_i >= 0
    
    # Convert to minimization: minimize -v
    # Variables: [p_1, ..., p_m, v]
    c = np.zeros(m + 1)
    c[-1] = -1  # Maximize v <=> minimize -v
    
    # Inequality constraints: -sum_i p_i * A[i,j] + v <= 0 for all j
    A_ub = []
    b_ub = []
    for j in range(n):
        row = [-payoff_matrix_p1[i, j] for i in range(m)] + [1]
        A_ub.append(row)
        b_ub.append(0)
    
    # Equality constraint: sum_i p_i = 1
    A_eq = [[1] * m + [0]]
    b_eq = [1]
    
    # Bounds: p_i >= 0, v unbounded
    bounds = [(0, None)] * m + [(None, None)]
    
    result = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, 
                     bounds=bounds, method='highs')
    
    if not result.success:
        # Fallback to uniform strategy
        return np.ones(m) / m, np.ones(n) / n, 0.0
    
    strategy_p1 = result.x[:m]
    game_value = result.x[-1]
    
    # Solve for player 2's strategy (column player minimizes)
    # Variables: [q_1, ..., q_n, u]
    c2 = np.zeros(n + 1)
    c2[-1] = 1  # Minimize u
    
    # Inequality constraints: sum_j q_j * A[i,j] - u <= 0 for all i
    A_ub2 = []
    b_ub2 = []
    for i in range(m):
        row = [payoff_matrix_p1[i, j] for j in range(n)] + [-1]
        A_ub2.append(row)
        b_ub2.append(0)
    
    A_eq2 = [[1] * n + [0]]
    b_eq2 = [1]
    bounds2 = [(0, None)] * n + [(None, None)]
    
    result2 = linprog(c2, A_ub=A_ub2, b_ub=b_ub2, A_eq=A_eq2, b_eq=b_eq2,
                      bounds=bounds2, method='highs')
    
    if not result2.success:
        strategy_p2 = np.ones(n) / n
    else:
        strategy_p2 = result2.x[:n]
    
    return strategy_p1, strategy_p2, game_value


def build_game_tree(game_data):
    """
    Build the game tree structure from JSON data.

    Keys are (state, round) — Markovian, not history-based.

    WHY: SPNE strategies depend only on (state, round), not on the path taken
    to reach that state.  Using full-history keys causes exponential blowup
    (e.g. 11 actions x 4 outcomes x 4 rounds -> >100M nodes) while producing
    the same LP answer at every duplicate.  State-keyed memoisation reduces
    this to O(reachable_states x rounds) nodes — 90 nodes for the 4v4 game.

    Returns:
        tree: dict mapping (state, round) -> stage game info
    """
    max_rounds = game_data['meta']['max_rounds']
    initial_state = game_data['initial_state']
    terminal_states = set(game_data['terminal_states'])

    actions = game_data['actions']
    players = game_data['meta']['players']
    p1_name, p2_name = players[0], players[1]

    transitions = game_data['transitions']
    round_1     = transitions.get('round_1', {})
    round_template = transitions.get('round_template', {})

    tree = {}

    def get_transitions(state, round_num):
        if round_1 and round_num == 1:
            return round_1.get(state, {})
        return round_template.get(state, {})

    def build_tree_recursive(state, round_num):
        if state in terminal_states or round_num > max_rounds:
            return
        key = (state, round_num)
        if key in tree:          # Markovian memoisation — already solved
            return

        trans = get_transitions(state, round_num)
        if not trans:
            return

        # Derive available actions from the transition dict keys.
        # This is correct for both legacy (one-per-count) and multi-config
        # (action_min_aircraft) formats — the JSON encodes the right subsets.
        p1_actions = list(trans.keys())
        first_p1_entry = next(iter(trans.values()), {})
        p2_actions = list(first_p1_entry.keys()) if first_p1_entry else list(actions[p2_name])

        children = []
        for a1 in p1_actions:
            for a2 in p2_actions:
                outcomes = trans.get(a1, {}).get(a2, {})
                for next_state, prob in outcomes.items():
                    if prob > 0:
                        child_key = (next_state, round_num + 1)
                        children.append((a1, a2, next_state, prob, child_key))
                        build_tree_recursive(next_state, round_num + 1)

        tree[key] = {
            'state':      state,
            'round':      round_num,
            'p1_actions': p1_actions,
            'p2_actions': p2_actions,
            'transitions': trans,
            'children':   children,
        }

    build_tree_recursive(initial_state, 1)
    return tree



def solve_stage_game_with_continuation(node_info, continuation_values, terminal_utilities, terminal_states, max_rounds):
    """
    Solve a single stage game given continuation values.
    
    Args:
        node_info: dict with stage game information
        continuation_values: dict mapping (state, round+1) -> value
        terminal_utilities: dict of terminal utilities
        terminal_states: set of terminal states
        max_rounds: maximum rounds
        
    Returns:
        (strategy_p1, strategy_p2, expected_value)
    """
    state = node_info['state']
    round_num = node_info['round']
    p1_actions = node_info['p1_actions']
    p2_actions = node_info['p2_actions']
    children = node_info['children']
    
    m, n = len(p1_actions), len(p2_actions)
    payoff_matrix = np.zeros((m, n))
    
    # Build payoff matrix incorporating continuation values
    for i, a1 in enumerate(p1_actions):
        for j, a2 in enumerate(p2_actions):
            expected_payoff = 0.0
            
            # Find all outcomes for this action pair
            for child_info in children:
                c_a1, c_a2, next_state, prob, child_key = child_info
                if c_a1 == a1 and c_a2 == a2:
                    if next_state in terminal_states or round_num + 1 > max_rounds:
                        # Terminal payoff
                        expected_payoff += prob * terminal_utilities.get(next_state, 0)
                    else:
                        # Continuation value
                        cont_val = continuation_values.get(child_key, 0)
                        expected_payoff += prob * cont_val
            
            payoff_matrix[i, j] = expected_payoff
    
    # Solve the stage game
    if m == 1 and n == 1:
        # Trivial case
        return np.array([1.0]), np.array([1.0]), payoff_matrix[0, 0]
    
    strategy_p1, strategy_p2, value = solve_zero_sum_stage_game(payoff_matrix)
    
    return strategy_p1, strategy_p2, value


def backward_induction_solve(game_data, num_workers=None):
    """
    Solve the repeated simultaneous-move game using backward induction.
    
    Returns:
        strategies: dict mapping (state, round) -> (strategy_p1, strategy_p2)
        values: dict mapping (state, round) -> expected_value
    """
    if num_workers is None:
        num_workers = max(1, mp.cpu_count() - 1)
    
    print(f"Building game tree...")
    tree = build_game_tree(game_data)
    print(f"Game tree has {len(tree)} nodes")
    
    max_rounds = game_data['meta']['max_rounds']
    terminal_states = set(game_data['terminal_states'])
    terminal_utilities = game_data['terminal_utilities']
    
    strategies = {}
    values = {}
    
    # Group nodes by round for parallel processing
    nodes_by_round = defaultdict(list)
    for key, node_info in tree.items():
        nodes_by_round[node_info['round']].append((key, node_info))
    
    print(f"\nSolving backward from round {max_rounds} to round 1...")
    
    # Backward induction: start from last round
    for round_num in range(max_rounds, 0, -1):
        nodes = nodes_by_round[round_num]
        if not nodes:
            continue
        
        print(f"\n  Round {round_num}: {len(nodes)} subgames to solve")
        
        # Solve all stage games at this round in parallel
        if num_workers > 1 and len(nodes) > 1:
            solve_func = partial(solve_stage_game_with_continuation,
                                continuation_values=values,
                                terminal_utilities=terminal_utilities,
                                terminal_states=terminal_states,
                                max_rounds=max_rounds)
            
            with mp.Pool(num_workers) as pool:
                results = pool.map(solve_func, [node_info for _, node_info in nodes])
        else:
            results = []
            for _, node_info in nodes:
                result = solve_stage_game_with_continuation(
                    node_info, values, terminal_utilities, terminal_states, max_rounds
                )
                results.append(result)
        
        # Store results
        for (key, node_info), (strat_p1, strat_p2, value) in zip(nodes, results):
            strategies[key] = (strat_p1, strat_p2)
            values[key] = value
        
        print(f"    Completed. Round {round_num} value: {values.get(nodes[0][0], 0):.6f}")
    
    return strategies, values


def export_strategies_to_csv(game_data, strategies, output_prefix):
    """
    Export strategies to CSV format compatible with the visualizer.
    Infoset keys use the compact Markovian format: i{player}_{round}_{state}
    """
    players = game_data['meta']['players']
    p1_name, p2_name = players[0], players[1]

    # Prepare CSV data
    csv1_lines = ["Infoset,Strategy"]
    csv2_lines = ["Infoset,Strategy"]

    for key, (strat_p1, strat_p2) in sorted(strategies.items()):
        state, round_num = key

        # Compact infoset name: i{player}_{round}_{state}
        infoset1 = f"i1_{round_num}_{state}"
        infoset2 = f"i2_{round_num}_{state}"

        probs1 = ','.join(f"{p:.6f}" for p in strat_p1)
        probs2 = ','.join(f"{p:.6f}" for p in strat_p2)
        csv1_lines.append(f"{infoset1},{probs1}")
        csv2_lines.append(f"{infoset2},{probs2}")

    # Write CSV files
    os.makedirs(os.path.dirname(output_prefix) if os.path.dirname(output_prefix) else '.', exist_ok=True)

    with open(f"{output_prefix}_1.csv", 'w') as f:
        f.write('\n'.join(csv1_lines))
    
    with open(f"{output_prefix}_2.csv", 'w') as f:
        f.write('\n'.join(csv2_lines))
    
    print(f"\n✅ Strategies exported:")
    print(f"   Player 1 ({p1_name}): {output_prefix}_1.csv")
    print(f"   Player 2 ({p2_name}): {output_prefix}_2.csv")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Backward Induction Solver for Repeated Simultaneous Games')
    parser.add_argument('--game', type=str, required=True, help='Path to game JSON file')
    parser.add_argument('--output', type=str, required=True, help='Output prefix for strategy CSV files')
    parser.add_argument('--workers', type=int, default=None, help='Number of parallel workers')
    
    args = parser.parse_args()
    
    # Load game
    print(f"Loading game from {args.game}...")
    with open(args.game, 'r') as f:
        game_data = json.load(f)
    
    print(f"\nGame: {game_data['meta']['game']}")
    print(f"Players: {game_data['meta']['players']}")
    print(f"Max rounds: {game_data['meta']['max_rounds']}")
    print(f"Zero-sum: {game_data['meta']['zero_sum']}")
    
    # Solve using backward induction
    print("\n" + "="*60)
    print("SOLVING USING BACKWARD INDUCTION FOR SUBGAME PERFECTION")
    print("="*60)
    
    strategies, values = backward_induction_solve(game_data, args.workers)
    
    # Print root value
    initial_state = game_data['initial_state']
    root_key = (initial_state, 1)
    root_value = values.get(root_key, 0)
    
    print("\n" + "="*60)
    print(f"SOLUTION FOUND")
    print("="*60)
    print(f"Root value (Player 1): {root_value:.6f}")
    
    if root_key in strategies:
        strat_p1, strat_p2 = strategies[root_key]
        print(f"\nRoot strategies:")
        actions_p1 = game_data['actions'][game_data['meta']['players'][0]]
        actions_p2 = game_data['actions'][game_data['meta']['players'][1]]
        print(f"  {game_data['meta']['players'][0]}:")
        for action, prob in zip(actions_p1, strat_p1):
            print(f"    {action}: {prob:.4f} ({prob*100:.2f}%)")
        print(f"  {game_data['meta']['players'][1]}:")
        for action, prob in zip(actions_p2, strat_p2):
            print(f"    {action}: {prob:.4f} ({prob*100:.2f}%)")
    
    # Export strategies
    export_strategies_to_csv(game_data, strategies, args.output)
    
    print("\n✅ Backward induction complete!")
