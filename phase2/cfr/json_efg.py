import json
import sys

def sanity_check(model):
    states = set(model["states"].keys())
    actions_R = model["actions"]["RED"]
    actions_B = model["actions"]["BLUE"]

    # Check terminal utilities
    for s in states:
        if s not in model["terminal_utilities"]:
            raise ValueError(f"Missing utility for state {s}")

    # Check transitions
    for round_k, round_data in model["transitions"].items():
        for state, red_moves in round_data.items():
            if state not in states:
                raise ValueError(f"Invalid state {state}")

            for r_action, blue_moves in red_moves.items():
                if r_action not in actions_R:
                    raise ValueError(f"Invalid RED action {r_action}")

                for b_action, probs in blue_moves.items():
                    if b_action not in actions_B:
                        raise ValueError(f"Invalid BLUE action {b_action}")

                    total = sum(probs.values())
                    if abs(total - 1.0) > 1e-6:
                        raise ValueError(
                            f"Probabilities do not sum to 1 for {round_k}, {state}, {r_action}, {b_action}"
                        )

                    for next_state in probs:
                        if next_state not in states:
                            raise ValueError(f"Invalid next state {next_state}")

    print("Sanity check passed.")


def compile_liteefg(model):
    out = []

    def node(path, content):
        out.append(f"node {path} {content}")

    def infoset(name, nodes):
        out.append(f"infoset {name} nodes " + " ".join(nodes))

    states = list(model["states"].keys())
    actions_R = model["actions"]["RED"]
    actions_B = model["actions"]["BLUE"]

    node("/", "chance actions " + f"{model['initial_state']}=1.0")

    for t in range(1, model["meta"]["rounds"] + 1):
        round_key = f"round_{t}"

        for s in states:
            base = f"/R{t}/{s}"
            node(base, "player 1 actions " + " ".join(actions_R))

            blue_nodes = []
            for aR in actions_R:
                p = f"{base}/P1:{aR}"
                node(p, "player 2 actions " + " ".join(actions_B))
                blue_nodes.append(p)

                for aB in actions_B:
                    trans = (
                        model["transitions"]
                        .get(round_key, {})
                        .get(s, {})
                        .get(aR, {})
                        .get(aB, {s: 1.0})
                    )

                    chance_path = f"{p}/P2:{aB}"
                    chance_actions = " ".join([f"{k}={v}" for k, v in trans.items()])
                    node(chance_path, "chance actions " + chance_actions)

                    for ns in trans:
                        if t == model["meta"]["rounds"]:
                            u = model["terminal_utilities"][ns]
                            node(
                                f"{chance_path}/{ns}",
                                f"leaf payoffs 1={u} 2={-u}"
                            )
                        else:
                            node(
                                f"{chance_path}/{ns}",
                                f"chance actions R{t+1}/{ns}=1.0"
                            )

            infoset(f"blue_r{t}_{s}", blue_nodes)

    return "\n".join(out)


if __name__ == "__main__":
    with open("air_wargame_model.json") as f:
        model = json.load(f)

    sanity_check(model)
    liteefg = compile_liteefg(model)

    with open("air_wargame.liteefg", "w") as f:
        f.write(liteefg)

    print("LiteEFG file generated: air_wargame.liteefg")
