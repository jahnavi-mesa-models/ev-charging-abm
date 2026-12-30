"""Spread stations or one hub, and how much does an app help, as demand grows?"""

import numpy as np

from model import City

SPREAD = [((3, 3), 4), ((3, 7), 4), ((7, 3), 4), ((7, 7), 4)]  # (position, ports)
HUB = [((5, 5), 16)]
SEEDS = range(20)


def average_time(stations, drivers_per_hour, app_share):
    """Average drive plus wait in minutes over 20 one-day runs."""
    totals = []
    for seed in SEEDS:
        city = City(
            stations,
            drivers_per_hour=drivers_per_hour,
            app_share=app_share,
            rng=seed,
        )
        city.run_for(24 * 60)
        for has_app in (False, True):
            totals += [
                d + w
                for d, w in zip(city.drive_times[has_app], city.wait_times[has_app])
            ]
    return np.mean(totals)


print("riders/hour | spread, no app | spread, 25% app | spread, all app | one hub")
for demand in (20, 28, 35, 42):
    none, quarter, full = (
        average_time(SPREAD, demand, share) for share in (0.0, 0.25, 1.0)
    )
    hub = average_time(HUB, demand, 0.0)
    print(f"{demand:>11} | {none:14.1f} | {quarter:15.1f} | {full:15.1f} | {hub:7.1f}")
