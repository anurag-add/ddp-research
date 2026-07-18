import json
import sys

INDENT = "  "


class GameWriter:
    def __init__(self, json_data):
        self.data = json_data

        # Meta
        self.players = self.data["meta"]["players"]
        self.max_rounds = self.data["meta"]["max_rounds"]

        # Game definition
        self.actions = self.data["actions"]
        self.transitions = self.data["transitions"]["round_template"]
        self.terminal_states = set(self.data["terminal_states"])
        self.utilities = self.data["terminal_utilities"]
        self.initial_state = self.data["initial_state"]

        # Output
        self.node_id = 0
        self.lines = []

    def new_node(self):
        nid = f"node{self.node_id}"
        self.node_id += 1
        return nid

    def write(self, line):
        self.lines.append(line)

    def compile(self):
        root = self.new_node()
        self.write(f"node {root} player {self.players[0]}")
        self.expand_state(root, self.initial_state, 1)
        return "\n".join(self.lines)

    def expand_state(self, parent, state, round_num):
        """
        Recursively expands (state, round) into the extensive-form tree.
        """

        # --- TERMINATION CONDITIONS ---
        if state in self.terminal_states or round_num > self.max_rounds:
            util = self.utilities[state]
            self.write(f"{INDENT}terminal {util}")
            return

        # --- PLAYER 1 (RED) ---
        if state not in self.transitions:
            raise ValueError(f"No transitions defined for non-terminal state {state}")

        legal_p1_actions = self.transitions[state].keys()

        for a1 in legal_p1_actions:
            n1 = self.new_node()
            self.write(f"{INDENT}{a1} {n1}")
            self.write(f"{INDENT}node {n1} player {self.players[1]}")

            # --- PLAYER 2 (BLUE), SIMULTANEOUS MOVE ---
            legal_p2_actions = self.transitions[state][a1].keys()

            for a2 in legal_p2_actions:
                n2 = self.new_node()
                self.write(f"{INDENT*2}{a2} {n2}")
                self.write(f"{INDENT*2}node {n2} chance")

                trans = self.transitions[state][a1][a2]

                # --- CHANCE NODE ---
                prob_sum = sum(trans.values())
                if abs(prob_sum - 1.0) > 1e-6:
                    raise ValueError(
                        f"Probabilities do not sum to 1 in state {state}, "
                        f"actions ({a1}, {a2}): sum={prob_sum}"
                    )

                for next_state, prob in trans.items():
                    n3 = self.new_node()
                    self.write(f"{INDENT*3}{prob} {n3}")
                    self.write(f"{INDENT*3}node {n3} player {self.players[0]}")
                    self.expand_state(n3, next_state, round_num + 1)


def main():
    if len(sys.argv) != 3:
        print("Usage: python json_to_game.py input.json output.game")
        sys.exit(1)

    input_json = sys.argv[1]
    output_game = sys.argv[2]

    with open(input_json, "r") as f:
        data = json.load(f)

    compiler = GameWriter(data)
    game_text = compiler.compile()

    with open(output_game, "w") as f:
        f.write(game_text)

    print(f"[OK] Compiled {input_json} → {output_game}")


if __name__ == "__main__":
    main()
