"""Where should scooter chargers go? Step 1: a square city, no real roads yet.

One time unit is one minute, one distance unit is one kilometre.
"""

import numpy as np
from mesa import DataCollector, Model
from mesa.experimental.continuous_space import ContinuousSpace, ContinuousSpaceAgent
from mesa.time import Schedule

CITY = 10.0  # the city is CITY x CITY km
SPEED = 20 / 60  # km per minute: scooters at 20 km/h


class Station(ContinuousSpaceAgent):
    """A charging station with a few ports and one queue."""

    def __init__(self, model, position, ports):
        super().__init__(model, model.space, position=position)
        self.ports = ports
        self.free_ports = ports
        self.queue = []

    def arrive(self, driver):
        self.queue.append(driver)
        self.start_next()

    def expected_wait(self):
        """What an app would show: minutes until a port is free for one more car."""
        cars_ahead = len(self.queue) - self.free_ports + 1
        return max(cars_ahead, 0) * self.model.mean_charge / self.ports

    def start_next(self):
        while self.free_ports and self.queue:
            driver = self.queue.pop(0)
            self.free_ports -= 1
            driver.waited = self.model.time - driver.reached_at
            self.model.drive_times[driver.has_app].append(driver.drive_time)
            self.model.wait_times[driver.has_app].append(driver.waited)
            self.model.schedule_event(
                self.finish, after=driver.charge_time, function_args=[driver]
            )

    def finish(self, driver):
        self.free_ports += 1
        driver.remove()
        self.start_next()


class Driver(ContinuousSpaceAgent):
    """Needs a charge, picks a station, drives there and queues.

    Without the app: the nearest station. With it: the shortest drive plus
    expected wait, judged on the queues at the moment of leaving.
    """

    def __init__(self, model, position, charge_time, has_app):
        super().__init__(model, model.space, position=position)
        self.charge_time = charge_time
        self.has_app = has_app

        def cost(station):
            drive = distance(position, station.position) / SPEED
            return drive + station.expected_wait() if has_app else drive

        station = min(model.stations, key=cost)
        self.drive_time = distance(position, station.position) / SPEED
        self.reached_at = None
        self.start = np.array(position, dtype=float)
        self.target = station.position.copy()
        self.left_at = model.time
        model.schedule_event(self.reach, after=self.drive_time, function_args=[station])

    def move(self):
        """Show where the rider is now: along x first, then along y."""
        left = (self.model.time - self.left_at) * SPEED
        position = self.start.copy()
        for axis in (0, 1):
            gap = self.target[axis] - self.start[axis]
            moved = min(left, abs(gap))
            position[axis] += np.sign(gap) * moved
            left -= moved
        self.position = position

    def reach(self, station):
        self.reached_at = self.model.time
        self.position = self.target
        station.arrive(self)


def distance(a, b):
    """City-block distance, as if streets form a grid."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class City(Model):
    def __init__(
        self, stations, drivers_per_hour=20, mean_charge=20, app_share=0.0, rng=None
    ):
        super().__init__(rng=rng)
        self.mean_charge = mean_charge
        self.app_share = app_share
        # one list for drivers without the app (False) and one for those with it
        self.drive_times = {False: [], True: []}
        self.wait_times = {False: [], True: []}
        self.space = ContinuousSpace([[0, CITY], [0, CITY]], random=self.random)
        self.stations = [Station(self, pos, ports) for pos, ports in stations]
        gap = 60 / drivers_per_hour
        self.schedule_recurring(
            self.new_driver,
            Schedule(interval=lambda model: model.rng.exponential(gap)),
        )
        self.datacollector = DataCollector(
            model_reporters={"Waiting": lambda m: sum(len(s.queue) for s in m.stations)}
        )

    def step(self):
        """Called once a minute: move riders and record how many are queuing."""
        for driver in self.agents_by_type.get(Driver, []):
            if driver.reached_at is None:
                driver.move()
        self.datacollector.collect(self)

    def new_driver(self):
        # 60% of demand is around the centre, the rest is anywhere
        if self.rng.random() < 0.6:
            position = self.rng.normal(CITY / 2, 1.5, size=2).clip(0, CITY)
        else:
            position = self.rng.uniform(0, CITY, size=2)
        charge_time = self.rng.exponential(self.mean_charge)
        # always draw, so every app_share gets the same drivers
        has_app = self.rng.random() < self.app_share
        Driver(self, position, charge_time, has_app)
