import sys
sys.path.insert(0, '../')
from planet_wars import issue_order


def attack_easiest_enemy(state):
    # (1) If we currently have a fleet in flight, abort plan.
    if len(state.my_fleets()) >= 1:
        return False

    # (2) Find our planet with the most ships.
    strongest_planet = max(state.my_planets(), key=lambda p: p.num_ships, default=None)

    # (3) Find the enemy planet with the fewest ships.
    easiest_target = min(state.enemy_planets(), key=lambda p: p.num_ships, default=None)

    if not strongest_planet or not easiest_target:
        # No legal source or destination
        return False
    else:
        # (4) Send a portion of ships from our strongest planet to the enemy planet.
        ships_to_send = strongest_planet.num_ships // 2
        return issue_order(state, strongest_planet.ID, easiest_target.ID, ships_to_send)


def expand_to_weak_neutral(state):
    # (1) If we currently have a fleet in flight, just do nothing.
    if len(state.my_fleets()) >= 1:
        return False

    # (2) Find our planet with the most ships.
    strongest_planet = max(state.my_planets(), key=lambda p: p.num_ships, default=None)

    # (3) Find the neutral planet with the fewest ships.
    weakest_neutral = min(state.neutral_planets(), key=lambda p: p.num_ships, default=None)

    if not strongest_planet or not weakest_neutral:
        # No legal source or destination
        return False
    else:
        # (4) Send a portion of ships from our strongest planet to the neutral planet.
        ships_to_send = strongest_planet.num_ships // 2
        return issue_order(state, strongest_planet.ID, weakest_neutral.ID, ships_to_send)
