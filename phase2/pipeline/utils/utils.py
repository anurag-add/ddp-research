# import LiteEFG
# from tqdm import tqdm
# import pyspiel
# import csv

# def train(graph, traverse_type, convergence_type, iter, print_freq, game_env="leduc_poker", output_strategy=False):
#     game = pyspiel.load_game(game_env)
#     env = LiteEFG.OpenSpielEnv(game, traverse_type=traverse_type, regenerate=False)
#     env.set_graph(graph)

#     pbar = tqdm(total=iter)
#     best_exp = 1e9

#     for i in range(iter):
#         graph.update_graph(env)
#         env.update_strategy(graph.current_strategy(), update_best=(convergence_type == "best-iterate"))
            
#         if i % print_freq == 0:
#             exploitability = sum(env.exploitability(graph.current_strategy(), convergence_type))
#             best_exp = min(best_exp, exploitability)
#             pbar.set_description(f'Exploitability: {exploitability:.8f}, Best: {best_exp:.8f}')
#             pbar.update(print_freq)

#     if output_strategy:
#         _, df_list = env.get_strategy(graph.current_strategy(), "avg-iterate")
#         for i, df in enumerate(df_list):
#             df['Infoset'] = df['Infoset'].apply(lambda x: x.replace('\n', '\\n'))
#             df.to_csv("strategy_" + str(i) + ".csv", quoting=csv.QUOTE_MINIMAL, quotechar='"')

import LiteEFG
from tqdm import tqdm
import pyspiel
import csv
import os

def train(graph, traverse_type, convergence_type, iter, print_freq,
          game_env="leduc_poker", game_type="openspiel", output_strategy=True):
    """
    game_env: when game_type == "openspiel", this is the OpenSpiel game string
              when game_type == "file", this is the path to the .game file
    game_type: "openspiel" or "file"
    """
    if game_type == "file":
        # if a relative path was provided, interpret it relative to repo root
        game_path = os.path.expanduser(game_env)
        
        print(f"Loading game from file: {game_path} ...")
        # env = LiteEFG.FileEnv(game_path, traverse_type=traverse_type, regenerate=False)
        env = LiteEFG.FileEnv(game_path, traverse_type=traverse_type)
        print("Game file loaded")

    else:
        # default: OpenSpiel game string
        print(f"Loading OpenSpiel game '{game_env}' ...")
        game = pyspiel.load_game(game_env)
        env = LiteEFG.OpenSpielEnv(game, traverse_type=traverse_type, regenerate=False)

    env.set_graph(graph)

    pbar = tqdm(total=iter)
    best_exp = 1e9

    for i in range(iter):
        graph.update_graph(env)
        env.update_strategy(graph.current_strategy(), update_best=(convergence_type == "best-iterate"))

        if i % print_freq == 0:
            exploitability = sum(env.exploitability(graph.current_strategy(), convergence_type))
            best_exp = min(best_exp, exploitability)
            pbar.set_description(f'Exploitability: {exploitability:.8f}, Best: {best_exp:.8f}')
            pbar.update(print_freq)

    # if output_strategy:
    #     _, df_list = env.get_strategy(graph.current_strategy(), "avg-iterate")
    #     for i, df in enumerate(df_list):
    #         df['Infoset'] = df['Infoset'].apply(lambda x: x.replace('\n', '\\n'))
    #         df.to_csv("strategy_" + str(i) + ".csv", quoting=csv.QUOTE_MINIMAL, quotechar='"')

    if output_strategy:
        import pandas as pd

        df_list = []
        try:
            # Old signature: get_strategy(strategy, type_name) -> (_, df_list)
            _, df_list = env.get_strategy(graph.current_strategy(), "avg-iterate")
            for i, df in enumerate(df_list):
                df['Infoset'] = df['Infoset'].apply(lambda x: x.replace('\n', '\\n'))
                df.to_csv("strategy/strategy_" + game_env + '_' + game_type + '_' + str(i) + ".csv", index=False, quoting=csv.QUOTE_MINIMAL, quotechar='"')
        except TypeError:
            # New signature: get_strategy(player: int, strategy: GraphNode, type_name: str)
            # Determine number of players
            n_players = None
            if hasattr(env, 'num_players'):
                val = env.num_players
                n_players = val() if callable(val) else val
            elif hasattr(env, 'players'):
                val = env.players
                n_players = val() if callable(val) else val
            elif hasattr(env, 'n_players'):
                val = env.n_players
                n_players = val() if callable(val) else val
            else:
                n_players = 2  # safe fallback

            try:
                n_players = int(n_players)
            except Exception:
                n_players = 2

            # Detect whether the env expects 0-based or 1-based player indices.
            base = None
            for candidate in (0, 1):
                try:
                    _ = env.get_strategy(candidate, graph.current_strategy(), "avg-iterate")
                    base = candidate
                    break
                except Exception:
                    continue
            if base is None:
                # If detection failed, fall back to 1-based (since your traceback suggested {1,...})
                base = 1

            for i in range(n_players):
                p = base + i
                try:
                    entries = env.get_strategy(p, graph.current_strategy(), "avg-iterate")
                except Exception as e:
                    print(f"Warning: couldn't get strategy for player {p}: {e}")
                    continue

                df = pd.DataFrame(entries, columns=['Infoset', 'Strategy'])
                # turn strategy list into a comma-separated string for CSV
                df['Strategy'] = df['Strategy'].apply(lambda s: ','.join(map(str, s)))
                df['Infoset'] = df['Infoset'].apply(lambda x: x.replace('\n', '\\n'))
                file_name = "strategies/" + game_env.split('/')[-1].split('.')[0] + '_' + str(p) + ".csv"
                df.to_csv(file_name, index=False, quoting=csv.QUOTE_MINIMAL, quotechar='"')
                print("Player", p, "strategy saved to", file_name)
                df_list.append(df)



def test():
    import sys
    import os
    import runpy

    package_dir = os.path.dirname(__file__)
    python_files = [file for file in os.listdir(package_dir) if file.endswith('.py') and file != '__init__.py' and file != 'utils.py']

    original_argv = sys.argv
    for file in python_files:
        module_name = f'{file[:-3]}'
        sys.argv = [module_name, '--iter', '1000', '--print_freq', '100', '--game', 'leduc_poker(suit_isomorphism=True)']
        runpy.run_module(module_name, run_name='__main__')
    
    sys.argv = original_argv

    print("Test Success")

if __name__ == "__main__":
    test()
