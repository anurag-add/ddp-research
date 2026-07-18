import json
import numpy as np
import sys
from scipy.optimize import linprog


def solve_zero_sum_matrix_game(payoff_matrix):
    """
    Solve zero-sum matrix game using LP
    Returns optimal strategies and value
    """

    m, n = payoff_matrix.shape

    # RED (row player)
    c = np.zeros(m + 1)
    c[-1] = -1

    A_ub = []
    b_ub = []

    for j in range(n):
        constraint = [-payoff_matrix[i, j] for i in range(m)] + [1]
        A_ub.append(constraint)
        b_ub.append(0)

    A_eq = [[1] * m + [0]]
    b_eq = [1]

    bounds = [(0, None)] * m + [(None, None)]

    res = linprog(
        c,
        A_ub=A_ub,
        b_ub=b_ub,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs",
    )

    red_strategy = res.x[:m]
    value = res.x[-1]

    # BLUE (column player)
    c = np.zeros(n + 1)
    c[-1] = 1

    A_ub = []
    b_ub = []

    for i in range(m):
        constraint = [payoff_matrix[i, j] for j in range(n)] + [-1]
        A_ub.append(constraint)
        b_ub.append(0)

    A_eq = [[1] * n + [0]]
    b_eq = [1]

    bounds = [(0, None)] * n + [(None, None)]

    res = linprog(
        c,
        A_ub=A_ub,
        b_ub=b_ub,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs",
    )

    blue_strategy = res.x[:n]

    return red_strategy, blue_strategy, value


def compute_spne(json_file):

    with open(json_file) as f:
        game = json.load(f)

    red_actions = game["actions"]["RED"]
    blue_actions = game["actions"]["BLUE"]

    transitions = game["transitions"]["round_template"]
    utilities = game["terminal_utilities"]

    terminal_states = set(game["terminal_states"])
    states = list(game["states"].keys())

    max_rounds = game["meta"]["max_rounds"]
    initial_state = game["initial_state"]

    # Value function
    V = {max_rounds + 1: {}}

    for s in states:
        V[max_rounds + 1][s] = utilities.get(s, 0)

    strategies = {}

    # Track reachable states
    reachable = {1: {initial_state}}

    for t in range(1, max_rounds + 1):

        if t not in reachable:
            continue

        for s in reachable[t]:

            if s not in transitions:
                continue

            for ra in transitions[s]:
                for ba in transitions[s][ra]:

                    for next_state in transitions[s][ra][ba]:

                        if t + 1 not in reachable:
                            reachable[t + 1] = set()

                        reachable[t + 1].add(next_state)

    # Backward induction
    for t in reversed(range(1, max_rounds + 1)):

        V[t] = {}

        for s in reachable.get(t, []):

            m = len(red_actions)
            n = len(blue_actions)

            payoff_matrix = np.zeros((m, n))

            for i, ra in enumerate(red_actions):

                if s not in transitions or ra not in transitions[s]:
                    continue

                for j, ba in enumerate(blue_actions):

                    if ba not in transitions[s][ra]:
                        continue

                    outcomes = transitions[s][ra][ba]

                    expected_value = 0

                    for next_state, prob in outcomes.items():

                        future_val = V[t + 1].get(
                            next_state,
                            utilities.get(next_state, 0)
                        )

                        expected_value += prob * future_val

                    payoff_matrix[i, j] = expected_value

            red_strat, blue_strat, val = solve_zero_sum_matrix_game(
                payoff_matrix
            )

            V[t][s] = val

            strategies[(t, s)] = {
                "RED": dict(zip(red_actions, red_strat)),
                "BLUE": dict(zip(blue_actions, blue_strat)),
                "value": val,
            }

    return strategies


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage:")
        print("python spne_solver.py <game_file.json>")
        sys.exit(1)

    game_file = sys.argv[1]

    strategies = compute_spne(game_file)

    print("\n===== SPNE STRATEGIES =====")

    for (t, s) in sorted(strategies):

        print(f"\nRound {t}, State {s}")
        print("RED:", strategies[(t, s)]["RED"])
        print("BLUE:", strategies[(t, s)]["BLUE"])
        print("Value:", strategies[(t, s)]["value"])