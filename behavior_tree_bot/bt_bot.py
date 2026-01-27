#!/usr/bin/env python
#

"""
// There is already a basic strategy in place here. You can use it as a
// starting point, or you can throw it out entirely and replace it with your
// own.
"""
import logging, traceback, sys, os, inspect
logging.basicConfig(filename=__file__[:-3] + '.log', filemode='w', level=logging.DEBUG)

currentdir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentdir = os.path.dirname(currentdir)
sys.path.append(parentdir)

from behavior_tree_bot.behaviors import *
from behavior_tree_bot.checks import *
from behavior_tree_bot.bt_nodes import Selector, Sequence, Action, Check

from planet_wars import PlanetWars, finish_turn


# You have to improve this tree or create an entire new one that is capable
# of winning against all the 5 opponent bots
def setup_behavior_tree():

    # Top-down construction of behavior tree
    root = Selector(name='High Level Ordering of Strategies')

    # --- Offensive Strategy ---
    offensive_sequence = Sequence(name='Offensive Strategy')
    ready_to_attack = Check(can_send_fleet)
    attack_action = Action(attack_strategic_enemy)
    offensive_sequence.child_nodes = [ready_to_attack, attack_action]

    # --- Expansion Strategy ---
    spread_sequence = Sequence(name='Spread Strategy')
    neutral_check = Check(nearest_neutral_planet_left)
    expand_action = Action(expand_to_closest_neutral_planet)
    spread_sequence.child_nodes = [neutral_check, expand_action]

    # --- Multi-Expansion Strategy ---
    multi_expand_sequence = Sequence(name='Multi Expansion Strategy')
    multi_expand_check = Check(nearest_neutral_planet_left)
    multi_expand_action = Action(expand_to_nearby_neutrals_multi)
    multi_expand_sequence.child_nodes = [multi_expand_check, multi_expand_action]

    #Defense
    defense_sequence = Sequence(name='Defensive Strategy')
    defense_check = Check(planet_under_threat)
    defense_action = Action(reinforce_planet)
    defense_sequence.child_nodes = [defense_check, defense_action]

    #Attack Close
    offensive_sequence_close = Sequence(name='Offensive Strategy 2')
    ready_to_attack_2 = Check(nearby_weak_enemy_planet)
    attack_action_2 = Action(attack_nearby_weak_enemy)
    offensive_sequence_close.child_nodes = [ready_to_attack_2, attack_action_2]

    # Try expanding first, then attacking, otherwise try attacking anyway
    root.child_nodes = [
        multi_expand_sequence,
        offensive_sequence,
        defense_sequence,
        offensive_sequence_close,
        spread_sequence,
    ]

    logging.info('\n' + root.tree_to_string())
    return root


# You don't need to change this function
def do_turn(state):
    behavior_tree.execute(planet_wars)


if __name__ == '__main__':
    logging.basicConfig(filename=__file__[:-3] + '.log', filemode='w', level=logging.DEBUG)

    behavior_tree = setup_behavior_tree()
    try:
        map_data = ''
        while True:
            current_line = input()
            if len(current_line) >= 2 and current_line.startswith("go"):
                planet_wars = PlanetWars(map_data)
                do_turn(planet_wars)
                finish_turn()
                map_data = ''
            else:
                map_data += current_line + '\n'

    except KeyboardInterrupt:
        print('ctrl-c, leaving ...')
    except Exception:
        traceback.print_exc(file=sys.stdout)
        logging.exception("Error in bot.")