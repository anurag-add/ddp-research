import json

IND = "  "  # two spaces per level


class GameWriter:
    def __init__(self, data):
        self.data = data
        self.players = data["meta"]["players"]
        self.max_rounds = data["meta"]["max_rounds"]
        self.transitions = data["transitions"]["round_template"]
        self.terminal_states = set(data["terminal_states"])
        self.utilities = data["terminal_utilities"]

        self.node_id = 0
        self.lines = []

    def new_node(self):
        n = f"n{self.node_id}"
        self.node_id += 1
        return n

    def emit(self, indent, text):
        self.lines.append(f"{IND * indent}{text}")

    def build(self):
        root = self.new_node()
        self.emit(0, f"node {root} player {self.players[0]}")
        self.expand_state(
            state=self.data["initial_state"],
            round_num=1,
            indent=1
        )
        return "\n".join(self.lines)

    def expand_state(self, state, round_num, indent):
        # terminal or horizon
        if state in self.terminal_states or round_num > self.max_rounds:
            self.emit(indent, f"terminal {self.utilities[state]}")
            return

        # RED action
        for a_red, blue_map in self.transitions[state].items():
            red_node = self.new_node()
            self.emit(indent, f"{a_red} {red_node}")
            self.emit(indent, f"node {red_node} player {self.players[1]}")

            # BLUE action (simultaneous)
            for a_blue, outcome_dist in blue_map.items():
                blue_node = self.new_node()
                self.emit(indent + 1, f"{a_blue} {blue_node}")
                self.emit(indent + 1, f"node {blue_node} chance")

                # chance outcomes
                for next_state, prob in outcome_dist.items():
                    next_node = self.new_node()
                    self.emit(indent + 2, f"{prob} {next_node}")
                    self.emit(indent + 2, f"node {next_node} player {self.players[0]}")

                    # recurse strictly deeper
                    self.expand_state(
                        next_state,
                        round_num + 1,
                        indent + 3
                    )


if __name__ == "__main__":
    with open("small_dummy.json", "r") as f:
        data = json.load(f)

    writer = GameWriter(data)
    game_text = writer.build()

    with open("small_dummy_code.game", "w") as f:
        f.write(game_text)

    print("✔ Generated small_dummy_code.game")
