"""Delivery riders: the battery drains while riding and fills while charging."""

from mesa import Agent, Model
from mesa.experimental.continuous_values import ContinuousValue
from mesa.experimental.data_collection import Recorder

DRAIN = 100 / 240  # percent a minute: a full battery lasts 4 hours (made up)
FILL = 3.0  # percent a minute at a fast charger
SPEED = 20 / 60  # km a minute


class Station(Agent):
    """A few ports and one queue."""

    def __init__(self, model, position, ports):
        super().__init__(model)
        self.position, self.free, self.queue = position, ports, []

    def arrive(self, rider):
        self.queue.append(rider)
        self.start_next()

    def start_next(self):
        while self.free and self.queue:
            rider = self.queue.pop(0)
            self.free -= 1
            rider.state = "charging"
            rider.battery.rate = FILL


class Rider(Agent):
    """Rides until the battery is at 20%, then charges at the nearest station to 80%."""

    def __init__(self, model):
        super().__init__(model)
        self.state, self.station, self.charges, self.flat = "riding", None, 0, 0
        self.battery = ContinuousValue(self, self.random.uniform(25, 100), rate=-DRAIN)
        self.battery.when_below(20, self.go_to_charge)
        self.battery.when_above(80, self.leave)
        self.battery.when_below(0, self.ran_out)

    def go_to_charge(self):
        x, y = self.random.uniform(0, 10), self.random.uniform(0, 10)

        def km(s):
            return abs(x - s.position[0]) + abs(y - s.position[1])

        self.station = min(self.model.stations, key=km)
        self.state = "going"
        self.model.schedule_event(self.reach, after=km(self.station) / SPEED)

    def reach(self):
        self.state = "queuing"
        self.battery.rate = 0
        self.station.arrive(self)

    def leave(self):
        if self.state != "charging":  # also fires for a rider who starts above 80%
            return
        self.charges += 1
        self.state = "riding"
        self.battery.rate = -DRAIN
        self.station.free += 1
        self.station.start_next()

    def ran_out(self):
        self.flat += 1


class Fleet(Model):
    def __init__(self, riders=100, ports=4, rng=1):
        super().__init__(rng=rng)
        self.stations = [Station(self, (x, y), ports) for x in (3, 7) for y in (3, 7)]
        self.riders = [Rider(self) for _ in range(riders)]
        self.data_recorder = Recorder(self)
        self.states.track_agents(self.agents_by_type[Rider], "rider", "state")
        self.data_recorder.record(self.states["rider"], interval=10)
