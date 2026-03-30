# voyager_data.py

import numpy as np

# === Historical + Projected Voyager 1 Data ===
VOYAGER_EVENTS = [
    {"year": 1977, "event": "Launch", "coords": (0, 0, 0)},
    {"year": 1978, "event": "Cruise", "coords": (2.5e7, 1e6, 0)},
    {"year": 1979, "event": "Jupiter Flyby", "coords": (7.78e8, 0, 0)},
    {"year": 1980, "event": "Saturn Flyby", "coords": (1.43e9, 5e7, 0)},
    {"year": 1981, "event": "Interplanetary Cruise", "coords": (2e9, 1e8, 0)},
    {"year": 1982, "event": "Interplanetary Cruise", "coords": (2.5e9, 1.2e8, 2e7)},
    {"year": 1983, "event": "Interplanetary Cruise", "coords": (3e9, 1.5e8, 5e7)},
    {"year": 1984, "event": "Interplanetary Cruise", "coords": (3.25e9, 1.8e8, 6e7)},
    {"year": 1985, "event": "Interplanetary Cruise", "coords": (3.5e9, 2e8, 5e7)},
    {"year": 1986, "event": "Interplanetary Cruise", "coords": (4e9, 2.2e8, 6e7)},
    {"year": 1987, "event": "Interplanetary Cruise", "coords": (4.5e9, 2.4e8, 7e7)},
    {"year": 1988, "event": "Interplanetary Cruise", "coords": (5e9, 2.6e8, 8e7)},
    {"year": 1989, "event": "Interplanetary Cruise", "coords": (5.5e9, 2.8e8, 9e7)},
    {"year": 1990, "event": "Family Portrait", "coords": (6e9, 1e9, 0)},
    {"year": 1991, "event": "Interstellar Approach", "coords": (6.5e9, 1.1e9, 1e8)},
    {"year": 1992, "event": "Interstellar Approach", "coords": (7e9, 1.2e9, 2e8)},
    {"year": 1993, "event": "Interstellar Approach", "coords": (7.3e9, 1.3e9, 2.5e8)},
    {"year": 1994, "event": "Interstellar Approach", "coords": (7.6e9, 1.4e9, 3e8)},
    {"year": 1995, "event": "Interstellar Approach", "coords": (8e9, 1.5e9, 5e8)},
    {"year": 2000, "event": "Heliosheath Entry", "coords": (1.0e10, 2e9, 7e8)},
    {"year": 2005, "event": "Heliosheath Cruise", "coords": (1.2e10, 2.2e9, 9e8)},
    {"year": 2010, "event": "Heliosheath Cruise", "coords": (1.5e10, 2.5e9, 1e9)},
    {"year": 2012, "event": "Entered Interstellar Space", "coords": (1.8e10, 2e9, 1e9)},
    {"year": 2015, "event": "Interstellar Cruise", "coords": (2.0e10, 2.5e9, 1.2e9)},
    {"year": 2020, "event": "Interstellar Cruise", "coords": (2.2e10, 2.8e9, 1.4e9)},
    {"year": 2025, "event": "Current Position", "coords": (2.4e10, 3e9, 1.5e9)},
    # Projected positions (linear extrapolation based on recent velocity)
    {"year": 2030, "event": "Projected", "coords": (2.64e10, 3.3e9, 1.65e9)},
    {"year": 2035, "event": "Projected", "coords": (2.88e10, 3.6e9, 1.8e9)},
    {"year": 2040, "event": "Projected", "coords": (3.12e10, 3.9e9, 1.95e9)},
    {"year": 2045, "event": "Projected", "coords": (3.36e10, 4.2e9, 2.1e9)},
    {"year": 2050, "event": "Deep Interstellar", "coords": (3.6e10, 4.5e9, 2.25e9)},
]

# Pre-compute arrays for fast lookup
YEARS = np.array([e['year'] for e in VOYAGER_EVENTS])
COORDS = np.array([e['coords'] for e in VOYAGER_EVENTS])

# Compute segment velocities (km/year)
delta_years = np.diff(YEARS)
VELS = np.diff(COORDS, axis=0) / delta_years[:, np.newaxis]

def get_position_and_velocity(year):
    """
    Interpolate position and velocity at given year.
    """
    if len(VELS) == 0:
        return COORDS[0], np.zeros(3)
    if year <= YEARS[0]:
        return COORDS[0], np.zeros(3)
    if year >= YEARS[-1]:
        # Extrapolate using last velocity
        last_pos = COORDS[-1]
        last_vel = VELS[-1]
        delta_t = year - YEARS[-1]
        pos = last_pos + last_vel * delta_t
        return pos, last_vel
    
    # Find segment
    idx = np.searchsorted(YEARS, year) - 1
    if idx < 0 or idx >= len(VELS):
        return COORDS[0], np.zeros(3)
    t = (year - YEARS[idx]) / (YEARS[idx+1] - YEARS[idx])
    pos = COORDS[idx] + t * (COORDS[idx+1] - COORDS[idx])
    vel = VELS[idx]
    return pos, vel

def simulate_future(start_year, years_ahead=10, speed_factor=1.0, noise_std=0.01):
    """
    Simulate future trajectory.
    - speed_factor: multiply velocity
    - noise_std: relative noise per year
    """
    pos, vel = get_position_and_velocity(start_year)
    sim_years = np.arange(start_year, start_year + years_ahead + 1)
    sim_pos = np.zeros((len(sim_years), 3))
    sim_pos[0] = pos
    current_vel = vel * speed_factor
    
    for i in range(1, len(sim_years)):
        delta_t = sim_years[i] - sim_years[i-1]
        noise = np.random.normal(0, noise_std * np.linalg.norm(current_vel), 3)
        current_vel += noise  # Small perturbation
        sim_pos[i] = sim_pos[i-1] + current_vel * delta_t
    
    return sim_years, sim_pos

def heliocentric_distance(pos):
    """Distance from Sun in AU (1 AU = 1.496e8 km)"""
    dist_km = np.linalg.norm(pos)
    return dist_km / 1.496e8

def speed_km_s(vel_km_year):
    """Convert velocity from km/year to km/s"""
    return np.linalg.norm(vel_km_year) / (365.25 * 24 * 3600)
