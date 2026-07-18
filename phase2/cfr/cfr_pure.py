from collections import defaultdict

# ============================================================
# NODE
# ============================================================

class Node:
    def __init__(self, kind, player=None):
        self.kind = kind            # "player", "chance", "terminal"
        self.player = player        # 0 / 1 for player nodes
        self.children = {}          # action/prob -> Node
        self.probs = {}             # prob -> prob (chance only)
        self.utility = None         # terminal payoff


# ============================================================
# STABLE .GAME PARSER (NO INDENT ASSUMPTIONS)
# ============================================================

def parse_game(filename):
    with open(filename, "r") as f:
        lines = [l.rstrip() for l in f if l.strip()]

    stack = []          # [(indent, node)]
    last_edge = None    # ("player", action) or ("chance", prob)
    root = None

    for line in lines:
        indent = len(line) - len(line.lstrip())
        tokens = line.strip().split()

        # pop finished nodes
        while stack and stack[-1][0] >= indent:
            stack.pop()

        # ---------------- NODE ----------------
        if tokens[0] == "node":
            _, name, kind, *rest = tokens

            if kind == "player":
                raw = rest[0]
                player = 0 if raw in ("RED", "0") else 1
                node = Node("player", player)
            elif kind == "chance":
                node = Node("chance")
            else:
                raise RuntimeError(f"Unknown node type {kind}")

            if stack:
                parent = stack[-1][1]
                edge_type, edge_label = last_edge

                parent.children[edge_label] = node
                if parent.kind == "chance":
                    parent.probs[edge_label] = edge_label
            else:
                root = node

            stack.append((indent, node))
            last_edge = None

        # ---------------- TERMINAL ----------------
        elif tokens[0] == "terminal":
            node = Node("terminal")
            node.utility = float(tokens[1])

            parent = stack[-1][1]
            edge_type, edge_label = last_edge

            parent.children[edge_label] = node
            if parent.kind == "chance":
                parent.probs[edge_label] = edge_label

            last_edge = None

        # ---------------- EDGE ----------------
        else:
            label = tokens[0]
            parent = stack[-1][1]

            if parent.kind == "player":
                last_edge = ("player", label)
            elif parent.kind == "chance":
                last_edge = ("chance", float(label))
            else:
                raise RuntimeError("Edge under terminal node")

    return root


# ============================================================
# VANILLA CFR
# ============================================================

class CFR:
    def __init__(self, root):
        self.root = root
        self.regret = defaultdict(lambda: defaultdict(float))
        self.strategy_sum = defaultdict(lambda: defaultdict(float))

    def regret_matching(self, infoset):
        regrets = self.regret[infoset]
        pos = {a: max(0.0, r) for a, r in regrets.items()}
        s = sum(pos.values())
        if s > 0:
            return {a: r / s for a, r in pos.items()}
        return {a: 1.0 / len(regrets) for a in regrets}

    def cfr(self, node):
        if node.kind == "terminal":
            return node.utility

        if node.kind == "chance":
            return sum(
                node.probs[a] * self.cfr(child)
                for a, child in node.children.items()
            )

        infoset = id(node)
        actions = node.children.keys()

        for a in actions:
            self.regret[infoset].setdefault(a, 0.0)
            self.strategy_sum[infoset].setdefault(a, 0.0)

        strategy = self.regret_matching(infoset)

        node_value = 0.0
        action_value = {}

        for a in actions:
            action_value[a] = self.cfr(node.children[a])
            node_value += strategy[a] * action_value[a]

        for a in actions:
            self.regret[infoset][a] += action_value[a] - node_value
            self.strategy_sum[infoset][a] += strategy[a]

        return node_value

    def train(self, iters):
        for i in range(iters):
            self.cfr(self.root)
            if (i + 1) % 1000 == 0:
                print(f"Iteration {i+1}")

    def average_strategy(self):
        return {
            infoset: {
                a: v / sum(actions.values())
                for a, v in actions.items()
            }
            for infoset, actions in self.strategy_sum.items()
        }


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    GAME_FILE = "small_dummy_code.game"

    root = parse_game(GAME_FILE)
    solver = CFR(root)

    solver.train(10000)

    avg = solver.average_strategy()

    with open("avg_strategy.txt", "w") as f:
        for infoset, strat in avg.items():
            f.write(f"Infoset {infoset}\n")
            for a, p in strat.items():
                f.write(f"  {a}: {p:.4f}\n")
            f.write("\n")

    print("✔ Saved strategies to avg_strategy.txt")
