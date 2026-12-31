"""Where should scooter chargers go? In a square city, or on real roads.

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
            drive = model.route(position, station.position)[0] / SPEED
            return drive + station.expected_wait() if has_app else drive

        station = min(model.stations, key=cost)
        km, path = model.route(position, station.position)
        self.path, self.along = np.array(path), None
        self.drive_time = km / SPEED
        self.reached_at = None
        self.left_at = model.time
        model.schedule_event(self.reach, after=self.drive_time, function_args=[station])

    def move(self):
        """Show where the rider is now along its path."""
        if self.along is None:
            lengths = np.hypot(*np.diff(self.path, axis=0).T)
            self.along = np.concatenate(([0], np.cumsum(lengths)))
        travelled = (self.model.time - self.left_at) * SPEED
        self.position = np.array(
            [np.interp(travelled, self.along, self.path[:, axis]) for axis in (0, 1)]
        )

    def reach(self, station):
        self.reached_at = self.model.time
        self.position = self.path[-1]
        station.arrive(self)


def distance(a, b):
    """City-block distance, as if streets form a grid."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class City(Model):
    def __init__(
        self,
        stations,
        drivers_per_hour=20,
        mean_charge=20,
        app_share=0.0,
        rng=None,
        roads=None,
    ):
        """roads is a RoadMap. Without one, the city is a square with grid streets."""
        super().__init__(rng=rng)
        self.roads = roads
        self.size = np.array(
            [CITY, CITY] if roads is None else [roads.width, roads.height]
        )
        self.mean_charge = mean_charge
        self.app_share = app_share
        # one list for drivers without the app (False) and one for those with it
        self.drive_times = {False: [], True: []}
        self.wait_times = {False: [], True: []}
        self.space = ContinuousSpace(
            [[0, self.size[0]], [0, self.size[1]]], random=self.random
        )
        self.stations = [Station(self, self.snap(pos), ports) for pos, ports in stations]
        gap = 60 / drivers_per_hour
        self.schedule_recurring(
            self.new_driver,
            Schedule(interval=lambda model: model.rng.exponential(gap)),
        )
        self.datacollector = DataCollector(
            model_reporters={"Waiting": lambda m: sum(len(s.queue) for s in m.stations)}
        )

    def snap(self, point):
        """The nearest place a rider or station can be: any point, or a junction."""
        if self.roads is None:
            return np.array(point, dtype=float)
        return np.array(self.roads.position[self.roads.nearest(point)])

    def route(self, start, end):
        """The length in km and the corner points of the way from start to end."""
        if self.roads is None:
            corner = np.array([end[0], start[1]])
            return distance(start, end), [np.array(start), corner, np.array(end)]
        km, nodes = self.roads.route(self.roads.nearest(start), self.roads.nearest(end))
        return km, [np.array(self.roads.position[n]) for n in nodes]

    def step(self):
        """Called once a minute: move riders and record how many are queuing."""
        for driver in self.agents_by_type.get(Driver, []):
            if driver.reached_at is None:
                driver.move()
        self.datacollector.collect(self)

    def new_driver(self):
        # 60% of demand is around the centre, the rest is anywhere
        if self.rng.random() < 0.6:
            position = self.rng.normal(self.size / 2, 1.5).clip(0, self.size)
        else:
            position = self.rng.uniform(0, self.size)
        charge_time = self.rng.exponential(self.mean_charge)
        # always draw, so every app_share gets the same drivers
        has_app = self.rng.random() < self.app_share
        Driver(self, self.snap(position), charge_time, has_app)
