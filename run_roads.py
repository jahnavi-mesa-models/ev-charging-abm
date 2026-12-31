"""The same question as run.py, with riders on the real roads of Bangalore."""

import numpy as np

from model import City
from roads import RoadMap

ROADS = RoadMap()
SEEDS = range(20)


def at(x, y):
    """A position as shares of the width and height of the map."""
    return (x * ROADS.width, y * ROADS.height)


SPREAD = [(at(x, y), 4) for x in (0.3, 0.7) for y in (0.3, 0.7)]
HUB = [(at(0.5, 0.5), 16)]


def average_time(stations, drivers_per_hour, app_share):
    """Average drive plus wait in minutes over 20 one-day runs."""
    totals = []
    for seed in SEEDS:
        city = City(
            stations,
            drivers_per_hour=drivers_per_hour,
            app_share=app_share,
            rng=seed,
            roads=ROADS,
        )
        city.run_for(24 * 60)
        for has_app in (False, True):
            totals += [
                d + w
                for d, w in zip(city.drive_times[has_app], city.wait_times[has_app])
            ]
    return np.mean(totals)


print(
    f"{len(ROADS.ids)} junctions, map {ROADS.width:.1f} x {ROADS.height:.1f} km"
)
print("riders/hour | spread, no app | spread, 25% app | spread, all app | one hub")
for demand in (20, 28, 35, 42):
    none, quarter, full = (
        average_time(SPREAD, demand, share) for share in (0.0, 0.25, 1.0)
    )
    hub = average_time(HUB, demand, 0.0)
    print(f"{demand:>11} | {none:14.1f} | {quarter:15.1f} | {full:15.1f} | {hub:7.1f}")
