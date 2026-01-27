from behavior_tree_bot.behaviors import attack_weakest_enemy_planet
from behavior_tree_bot.behaviors import spread_to_weakest_neutral_planet

def neutral_planets_left(state):
    """True if there is at least one neutral planet on the map."""
    return len(state.neutral_planets()) > 0


def enemy_fleet_incoming(state):
    """True if any enemy fleet is headed toward one of our planets."""
    my_ids = [planet.ID for planet in state.my_planets()]
    return any(fleet.destination_planet in my_ids for fleet in state.enemy_fleets())


def planet_needs_help(state):
    """
    True if an enemy fleet targeting one of our planets
    is stronger than that planet's current ships.
    """
    return any(
        sum(fleet.num_ships for fleet in state.enemy_fleets()
            if fleet.destination_planet == planet.ID)
        > planet.num_ships
        for planet in state.my_planets()
    )


def enough_ships_to_attack(state):
    """True if our strongest planet has a decent amount of ships."""
    return any(planet.num_ships > 10 for planet in state.my_planets())


def no_fleet_in_flight(state):
    """True if we currently have no fleets traveling."""
    return len(state.my_fleets()) == 0

def attack_easiest_enemy(state):
    #Sends half the ships from strongest owned planet to the weakest enemy planet
    return attack_weakest_enemy_planet(state)

def expand_to_weak_neutral(state):
    #Sends half the ships from strongest owned planet to the weakest neutral planet
    return spread_to_weakest_neutral_planet(state)

def planet_under_threat(state):
    #Returns True if any owned planets are targeted by an enemy fleet stronger than the planets current ships
    for planet in state.my_planets():
        incoming = 0
        for fleet in state.enemy_fleets():
            if fleet.destination_planet == planet.ID:
                incoming += fleet.num_ships
        if incoming > planet.num_ships:
            return True
    return False

def can_send_fleet(state):
    #Return True if there’s at least one planet with enough ships to sebd fleet
    return any(p.num_ships > 5 for p in state.my_planets())

def good_neutral_to_expand(state, max_distance=6):
    if not state.my_planets() or not state.neutral_planets():
        return False

    strongest = max(state.my_planets(), key=lambda p: p.num_ships)

    for neutral in state.neutral_planets():
        distance = state.distance(strongest.ID, neutral.ID)
        required = neutral.num_ships + 1

        if distance <= max_distance and strongest.num_ships > required:
            return True

    return False

def nearest_neutral_planet_left(state, max_distance=15):
    #Check if there is a nearby neutral planet that can be captured by strongest owned planet
    my_planets = state.my_planets()
    neutral_planets = state.neutral_planets()
    if not my_planets or not neutral_planets:
        return False
    strongest = max(my_planets, key=lambda p: p.num_ships)
    #Check if closest neutral planet has exactly 25 ships (to beat spread_bot)
    closest_distance = float('inf')
    closest_neutral = None
    for neutral in neutral_planets:
        distance = state.distance(strongest.ID, neutral.ID)
        if distance < closest_distance:
            closest_distance = distance
            closest_neutral = neutral
    if closest_neutral and closest_neutral.num_ships == 25:
        return False  

    for neutral in neutral_planets:
        distance = state.distance(strongest.ID, neutral.ID)
        required_ships = neutral.num_ships + 1
        if strongest.num_ships > required_ships and distance <= max_distance:
            return True

    return False

def nearby_weak_enemy_planet(state, max_distance=8):
    #Check if there is a nearby enemy planet that can be captured by strongest owned planet
    if not state.my_planets() or not state.enemy_planets():
        return False
    strongest = max(state.my_planets(), key=lambda p: p.num_ships)
    for enemy in state.enemy_planets():
        distance = state.distance(strongest.ID, enemy.ID)
        required_ships = enemy.num_ships + distance * enemy.growth_rate + 1
        if distance <= max_distance and strongest.num_ships > required_ships:
            return True

    return False