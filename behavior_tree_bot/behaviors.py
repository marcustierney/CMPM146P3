import sys
sys.path.insert(0, '../')
from planet_wars import issue_order


def attack_weakest_enemy_planet(state):
    # (1) If we currently have a fleet in flight, abort plan.
    if len(state.my_fleets()) >= 1:
        return False

    # (2) Find my strongest planet.
    strongest_planet = max(state.my_planets(), key=lambda t: t.num_ships, default=None)

    # (3) Find the weakest enemy planet.
    weakest_planet = min(state.enemy_planets(), key=lambda t: t.num_ships, default=None)

    if not strongest_planet or not weakest_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, weakest_planet.ID, strongest_planet.num_ships / 2)


def spread_to_weakest_neutral_planet(state):
    # (1) If we currently have a fleet in flight, just do nothing.
    if len(state.my_fleets()) >= 1:
        return False

    # (2) Find my strongest planet.
    strongest_planet = max(state.my_planets(), key=lambda p: p.num_ships, default=None)

    # (3) Find the weakest neutral planet.
    weakest_planet = min(state.neutral_planets(), key=lambda p: p.num_ships, default=None)

    if not strongest_planet or not weakest_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, weakest_planet.ID, strongest_planet.num_ships / 2)

def reinforce_planet(state):
    my_planets = state.my_planets()
    for planet in my_planets:
        #Calculate total enemy ships incoming to this planet
        incoming_enemy = 0
        for fleet in state.enemy_fleets():
            if fleet.destination_planet == planet.ID:
                incoming_enemy += fleet.num_ships

        if incoming_enemy > planet.num_ships:
            #Try to send reinforcements from other planets
            for source in my_planets:
                if source.ID != planet.ID and source.num_ships > incoming_enemy: 
                    #Send enough ships to cover the threat
                    issue_order(state, source.ID, planet.ID, incoming_enemy)
                    return True
    return False

def attack_strategic_enemy(state):
    strongest_owned = max(state.my_planets(), key=lambda p: p.num_ships, default=None)
    if not strongest_owned or not state.enemy_planets():
        return False
    #Attack enemy with highest growth or weakest defense
    target = None
    best_score = -1
    for enemy in state.enemy_planets():
        score = enemy.growth_rate / (enemy.num_ships + 1) 
        if score > best_score:
            best_score = score
            target = enemy  
    return issue_order(state, strongest_owned.ID, target.ID, strongest_owned.num_ships // 2)

def expand_to_closest_neutral_planet(state):
    my_planets = state.my_planets()
    neutral_planets = state.neutral_planets()

    if not my_planets or not neutral_planets:
        return False

    #Use strongest planet as source
    source = max(my_planets, key=lambda p: p.num_ships)

    best_target = None
    best_distance = float('inf')

    for neutral in neutral_planets:
        distance = state.distance(source.ID, neutral.ID)
        required = neutral.num_ships + 1

        if source.num_ships > required and distance < best_distance:
            best_distance = distance
            best_target = neutral

    if best_target:
        ships_needed = int(best_target.num_ships * 1.3) + 1 #scale attack size by 1.3 *VERY HELPFUL
        return issue_order(state, source.ID, best_target.ID, ships_needed)

    return False

def attack_closest_enemy_planet(state):
    if len(state.my_fleets()) > 0:
        return False
    
    my_planets = state.my_planets()
    enemy_planets = state.enemy_planets()
    if not my_planets or not enemy_planets:
        return False
    
    source = max(my_planets, key=lambda p: p.num_ships)
    best_target = None
    best_distance = float('inf')
    best_required = None
    for enemy in enemy_planets:
        distance = state.distance(source.ID, enemy.ID)
        #Ships needed to win on arrival
        required = enemy.num_ships + distance * enemy.growth_rate + 1
        if source.num_ships > required and distance < best_distance:
            best_target = enemy
            best_distance = distance
            best_required = required
    
    if best_target:
        return issue_order(state, source.ID, best_target.ID, best_required)
    return False

def attack_nearby_weak_enemy(state, max_distance=6):
    #Send a fleet from strongest planet to the nearest weak enemy planet within max_distance if possible
    if len(state.my_fleets()) > 0:
        return False

    my_planets = state.my_planets()
    enemy_planets = state.enemy_planets()

    if not my_planets or not enemy_planets:
        return False

    source = max(my_planets, key=lambda p: p.num_ships)
    best_target = None
    best_distance = float('inf')
    ships_needed = 0
    for enemy in enemy_planets:
        distance = state.distance(source.ID, enemy.ID)
        required = enemy.num_ships + distance * enemy.growth_rate + 1

        if distance <= max_distance and source.num_ships > required:
            if distance < best_distance:
                best_distance = distance
                best_target = enemy
                ships_needed = required
    if best_target:
        return issue_order(state, source.ID, best_target.ID, ships_needed)

    return False

def expand_to_nearby_neutrals_multi(state, min_ships=5, max_distance=50):
    my_planets = state.my_planets()
    neutral_planets = state.neutral_planets()
    if not my_planets or not neutral_planets:
        return False
    action_taken = False
    for source in my_planets:
        #Skip planets that don't have enough ships
        if source.num_ships <= min_ships:
            continue
        #Skip if planet already sent a fleet this turn
        fleets_sent_from_source = 0
        for f in state.my_fleets():
            if f.source_planet == source.ID:
                fleets_sent_from_source += 1
        if fleets_sent_from_source >= 1:
            continue
        #Find the nearest neutral planet within max_distance
        best_target = None
        best_distance = float('inf')

        for neutral in neutral_planets:
            distance = state.distance(source.ID, neutral.ID)
            required_ships = neutral.num_ships + 1

            if distance <= max_distance and source.num_ships > required_ships:
                if distance < best_distance:
                    best_distance = distance
                    best_target = neutral
        if best_target:
            ships_to_send = max(1, source.num_ships // 2)
            issued = issue_order(state, source.ID, best_target.ID, ships_to_send)
            if issued:
                action_taken = True
                neutral_planets.remove(best_target)
    return action_taken