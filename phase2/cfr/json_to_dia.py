import json
import sys
import networkx as nx
import matplotlib.pyplot as plt


# ============================================================
# BUILD LAYERED GRAPH FROM JSON
# ============================================================

def build_layered_graph(data):
    max_rounds = data["meta"]["max_rounds"]
    initial_state = data["initial_state"]
    terminal_states = set(data["terminal_states"])
    transitions = data["transitions"]["round_template"]

    G = nx.DiGraph()

    # Layers: round -> list of (state, round)
    layers = {0: [(initial_state, 0)]}
    visited = set([(initial_state, 0)])

    for round_num in range(max_rounds):
        if round_num not in layers:
            continue

        next_layer = []

        for state, r in layers[round_num]:
            from_label = f"{state}\nR{r}"
            G.add_node(from_label)

            # Stop if terminal
            if state in terminal_states:
                continue

            if state not in transitions:
                continue

            for red_action, blue_map in transitions[state].items():
                for blue_action, outcome_dist in blue_map.items():
                    action_label = f"{red_action} | {blue_action}"

                    for next_state, prob in outcome_dist.items():
                        next_node = (next_state, r + 1)

                        if next_node not in visited:
                            visited.add(next_node)
                            next_layer.append(next_node)

                        to_label = f"{next_state}\nR{r+1}"
                        G.add_node(to_label)

                        edge_label = f"{action_label}\np={prob}"
                        G.add_edge(from_label, to_label, label=edge_label)

        if next_layer:
            layers[round_num + 1] = next_layer

    return G, layers


# ============================================================
# DRAW LAYERED (NN-STYLE) GRAPH
# ============================================================

def draw_layered_graph(G, layers, output_file="state_transition_diagram.png"):
    pos = {}

    # Arrange layers horizontally
    for layer, nodes in layers.items():
        for i, (state, r) in enumerate(nodes):
            pos[f"{state}\nR{r}"] = (layer, -i)

    plt.figure(figsize=(14, 9))

    nx.draw(
        G,
        pos,
        with_labels=True,
        node_size=2500,
        font_size=8
    )

    edge_labels = nx.get_edge_attributes(G, "label")
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        font_size=6
    )

    plt.title("Layered State Transition Diagram (NN-style)")
    plt.axis("off")
    plt.savefig(output_file)
    plt.close()

    print(f"✔ Diagram saved to {output_file}")


# ============================================================
# MAIN ENTRY POINT
# ============================================================

if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python json_to_layered_graph.py <input_json_file>")
        sys.exit(1)

    json_file = sys.argv[1]

    with open(json_file, "r") as f:
        data = json.load(f)

    G, layers = build_layered_graph(data)
    draw_layered_graph(G, layers)
