"""
convert_game.py

Converts the JSON game description to .game format

Usage:
    python pipeline.py input.json output.game

Outputs:
 - The game instance file
"""

import json
import os
import sys

def sanitize_name(name: str) -> str:
    return "".join(c if c.isalnum() or c in ('_', '-') else '_' for c in name).replace('__','_')

def make_infoset_name(player, round_no, nodes_str):
    try:
        player_num = int(player)
    except Exception:
        raise ValueError("player must be 1 or 2 (int or numeric string)")
    if player_num not in (1, 2):
        raise ValueError("player must be 1 or 2")
    
    if nodes_str == "":
        return f"i{player}_{round_no}_"

    segs = [s for s in nodes_str.split('/') if s]
    groups = []
    current = ""
    i = 0

    def map_action(actor, action):
        actor = actor.strip().upper()
        action = action.strip().upper()
        if actor.startswith('P'):
            if action == 'HOLD':
                return 'H'
            if action.startswith('LAUNCH_'):
                suffix = action.split('_', 1)[1]
                return 'L' + suffix
            return action
        elif actor.startswith('C'):
            return action
        else:
            return action

    while i < len(segs):
        seg = segs[i]
        if ':' not in seg:
            i += 1
            continue
        actor, action = seg.split(':', 1)
        current += map_action(actor, action)
        actor_up = actor.strip().upper()

        if actor_up == 'P2':
            if i + 1 < len(segs) and ':' in segs[i + 1]:
                nxt_actor, nxt_action = segs[i + 1].split(':', 1)
                if nxt_actor.strip().upper() == 'C':
                    current += map_action(nxt_actor, nxt_action)
                    i += 1
            groups.append(current)
            current = ""

        i += 1

    if current:
        groups.append(current)

    joined = "|".join(groups)
    return f"i{player}_{round_no}_" + joined



def payoff_vector_for_state(state, term_utils, zero_sum, num_players):
    """
    Given single-value terminal utilities dict (state->value), return a list of payoffs
    per player. Policy:
      - if zero_sum and num_players==2: p1 = v, p2 = -v
      - else: p1 = v (if present) and others 0
    """
    v = term_utils.get(state, 0)
    if zero_sum and num_players == 2:
        return [v, -v]
    else:
        vec = [0]*num_players
        vec[0] = v
        return vec


def convert_json_to_gamefile(json_data, out_filepath):
    meta = json_data.get("meta", {})
    game_name = meta.get("game", "game")
    players = meta.get("players", [])
    zero_sum = meta.get("zero_sum", True)
    max_rounds = meta.get("max_rounds", 1)

    num_players = len(players)
    if num_players != 2:
        pass

    actions = json_data.get("actions", {})
    p1_name = players[0] if players else "P1"
    p2_name = players[1] if len(players) > 1 else "P2"

    p1_all_actions = actions.get(p1_name, [])
    p2_all_actions = actions.get(p2_name, [])

    # NEW: support action_min_aircraft for multi-config games
    min_ac_map = meta.get("action_min_aircraft", {})
    max_planes = max(
        max((v.get("blue", 0) for v in json_data.get("states", {}).values()), default=0),
        max((v.get("red",  0) for v in json_data.get("states", {}).values()), default=0),
    )
    if min_ac_map:
        p1_actions = {k: [a for a in p1_all_actions if min_ac_map.get(a, 0) <= k]
                      for k in range(max_planes + 1)}
        p2_actions = {k: [a for a in p2_all_actions if min_ac_map.get(a, 0) <= k]
                      for k in range(max_planes + 1)}
    else:
        p1_actions = {}
        total_planes_1 = len(p1_all_actions) - 1
        for num_planes in range(total_planes_1 + 1):
            p1_actions[num_planes] = p1_all_actions[:num_planes + 1]
        p2_actions = {}
        total_planes_2 = len(p2_all_actions) - 1
        for num_planes in range(total_planes_2 + 1):
            p2_actions[num_planes] = p2_all_actions[:num_planes + 1]
    total_planes_1 = max(p1_actions.keys())
    total_planes_2 = max(p2_actions.keys())

    if total_planes_1 < 1:
        p1_name, p2_name = p2_name, p1_name
        p1_all_actions, p2_all_actions = p2_all_actions, p1_all_actions
        total_planes_1, total_planes_2 = total_planes_2, total_planes_1


    states_raw = json_data.get("states", {})

    state_map = {
        state_name: (vals.get("blue", 0), vals.get("red", 0))
        for state_name, vals in states_raw.items()
    }


    initial_state = json_data.get("initial_state")
    terminal_states = set(json_data.get("terminal_states", []))
    terminal_utilities = json_data.get("terminal_utilities", {})

    transitions = json_data.get("transitions", {})
    round_1 = transitions.get("round_1", {})
    round_template = transitions.get("round_template", {})

    lines = []
    sanitized = sanitize_name(game_name).strip('_')
    output_file_rel = f"GameInstances/{sanitized}.txt"
    lines.append(f"# {game_name} instance with parameters:")
    lines.append("#")
    lines.append("# Opt {")
    lines.append(f"#     num_players: {num_players},")
    lines.append("# }")
    lines.append("#")

    p1_infosets = []
    p2_infosets = []


    def get_trans_map_for(state, round_number):
        """Return the transitions mapping for a state at given round.
           For round 1 use round_1; for others use round_template.
           Each mapping is expected to be:
             state -> action_p1 -> action_p2 -> { next_state: prob, ... }
        """
        if round_1 and round_number == 1:
            mapping = round_1.get(state, {})
        else:
            mapping = round_template.get(state, {})
        return mapping


    def expand_state(state, round_number, path):
        if state in terminal_states:
            return
        
        if round_number > max_rounds:
            return

        p1_node = path
        p1_infosets.append((round_number, [path]))

        num_planes_1, num_planes_2 = state_map[state]

        first_round = True
    
        player2infosets = []
        p1_actions_labels = " ".join(a for a in p1_actions[num_planes_1])
        lines.append(f"node {p1_node if p1_node else '/'} player 1 actions {p1_actions_labels}")

        for a_orig in p1_actions[num_planes_1]:
            a_label = a_orig
            p1_path = f"{p1_node}/P1:{a_label}"

            p2_actions_labels = " ".join(b for b in p2_actions[num_planes_2])
            lines.append(f"node {p1_path} player 2 actions {p2_actions_labels}")
            player2infosets.append((p1_path))

            for b_orig in p2_actions[num_planes_2]:
                b_label = b_orig
                p2_path = f"{p1_path}/P2:{b_label}"

                trans_map = get_trans_map_for(state, round_number)
                next_dist = {}
                if isinstance(trans_map, dict):
                    a_block = trans_map.get(a_orig, {})
                    if isinstance(a_block, dict):
                        pair_block = a_block.get(b_orig, {})
                        if isinstance(pair_block, dict):
                            next_dist = pair_block

                if not next_dist:
                    leaf_path = f"{p2_path}/C:TERMINAL_UNKNOWN"
                    payoffs = payoff_vector_for_state("TERMINAL_UNKNOWN", terminal_utilities, zero_sum, num_players)
                    pay_str = " ".join(f"{i+1}={payoffs[i]}" for i in range(num_players))
                    lines.append(f"node {leaf_path} leaf payoffs {pay_str}")
                    continue

                # if first_round:
                #     single_state = next(iter(next_dist.keys()))
                #     deterministic = True
                #     first_round = False
                # else:
                #     deterministic = False

                # if deterministic:
                #     next_path = f"{p2_path}"
                #     if (single_state in terminal_states) or (round_number >= max_rounds):
                #         payoffs = payoff_vector_for_state(single_state, terminal_utilities, zero_sum, num_players)
                #         pay_str = " ".join(f"{i+1}={payoffs[i]}" for i in range(num_players))
                #         lines.append(f"node {next_path} leaf payoffs {pay_str}")
                #     else:
                #         expand_state(single_state, round_number + 1, next_path)
                # else:
                if p2_path == "/":
                    for next_state, prob in next_dist.items():
                        next_path = f"/C:{next_state}"
                        if (next_state in terminal_states) or (round_number >= max_rounds):
                            payoffs = payoff_vector_for_state(next_state, terminal_utilities, zero_sum, num_players)
                            pay_str = " ".join(f"{i+1}={payoffs[i]}" for i in range(num_players))
                            lines.append(f"node {next_path} leaf payoffs {pay_str}")
                        else:
                            expand_state(next_state, round_number + 1, next_path)
                else:
                    chance_actions = " ".join(f"{s}={v}" for s, v in next_dist.items())
                    lines.append(f"node {p2_path} chance actions {chance_actions}")

                    for next_state, prob in next_dist.items():
                        next_path = f"{p2_path}/C:{next_state}"
                        if (next_state in terminal_states) or (round_number >= max_rounds):
                            payoffs = payoff_vector_for_state(next_state, terminal_utilities, zero_sum, num_players)
                            pay_str = " ".join(f"{i+1}={payoffs[i]}" for i in range(num_players))
                            lines.append(f"node {next_path} leaf payoffs {pay_str}")
                        else:
                            expand_state(next_state, round_number + 1, next_path)

        p2_infosets.append((round_number, player2infosets))

    if not initial_state:
        raise ValueError("initial_state missing in JSON")

    start_path = f""
    if initial_state in terminal_states or max_rounds == 0:
        payoffs = payoff_vector_for_state(initial_state, terminal_utilities, zero_sum, num_players)
        pay_str = " ".join(f"{i+1}={payoffs[i]}" for i in range(num_players))
        lines.append(f"node {start_path} leaf payoffs {pay_str}")
    else:
        expand_state(initial_state, 1, start_path)

    infoset_lines = []
    
    for round_no, nodes in p1_infosets:
        nodes_str = " ".join(nodes)
        node_name = make_infoset_name(1, round_no, nodes[0])
        infoset_lines.append(f"infoset {node_name} nodes {nodes_str if nodes_str else '/'}")

    for round_no, nodes in p2_infosets:
        nodes_str = " ".join(nodes)
        infoset_name = "/".join(nodes[0].split('/')[:-1]) if '/' in nodes[0] else ""
        node_name = make_infoset_name(2, round_no, infoset_name)
        infoset_lines.append(f"infoset {node_name} nodes {nodes_str if nodes_str else '/'}")

    infoset_lines.sort()

    if infoset_lines:
        lines.extend(infoset_lines)

    os.makedirs(os.path.dirname(out_filepath), exist_ok=True)
    with open(out_filepath, "w") as f:
        f.write("\n".join(lines))

    return out_filepath


def main(argv):
    if len(argv) < 3:
        print("Usage: python pipeline.py input.json output.game")
        return 1

    infile = argv[1]
    outfile = argv[2]
    with open(infile) as f:
        data = json.load(f)

    out= convert_json_to_gamefile(data, outfile)
    print(f"Converted -> {out}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
