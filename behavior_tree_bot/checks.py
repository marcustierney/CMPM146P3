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
    return any(planet.num_ships > 30 for planet in state.my_planets())


def no_fleet_in_flight(state):
    """True if we currently have no fleets traveling."""
    return len(state.my_fleets()) == 0
