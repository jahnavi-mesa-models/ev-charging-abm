"""How many drivers need the app before waits drop? Four spread-out stations."""

import numpy as np

from model import City

STATIONS = [((3, 3), 4), ((3, 7), 4), ((7, 3), 4), ((7, 7), 4)]  # (position, ports)
SEEDS = range(20)


def total_time(cities, has_app):
    """Average drive plus wait in minutes, for one kind of driver."""
    totals = [
        d + w
        for city in cities
        for d, w in zip(city.drive_times[has_app], city.wait_times[has_app])
    ]
    return f"{np.mean(totals):6.1f}" if totals else "     -"


print("app share | everyone | with app | without | still queuing at midnight")
for share in (0.0, 0.1, 0.25, 0.5, 0.75, 1.0):
    cities = []
    for seed in SEEDS:
        city = City(STATIONS, drivers_per_hour=28, app_share=share, rng=seed)
        city.run_for(24 * 60)
        cities.append(city)
    everyone = [
        d + w
        for city in cities
        for has_app in (False, True)
        for d, w in zip(city.drive_times[has_app], city.wait_times[has_app])
    ]
    stuck = np.mean([sum(len(s.queue) for s in city.stations) for city in cities])
    print(
        f"{share:>8.0%}  |  {np.mean(everyone):6.1f}  |  {total_time(cities, True)}"
        f"  | {total_time(cities, False)}  | {stuck:5.1f}"
    )

# for comparison: the same 16 ports in one hub in the centre
totals = []
for seed in SEEDS:
    city = City([((5, 5), 16)], drivers_per_hour=28, rng=seed)
    city.run_for(24 * 60)
    totals += [d + w for d, w in zip(city.drive_times[False], city.wait_times[False])]
print(f"one central hub with 16 ports: {np.mean(totals):.1f}")
