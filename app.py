"""Dashboard for the charging model. Run with: solara run app.py"""

import numpy as np
import solara
from matplotlib.collections import LineCollection
from mesa.visualization import SolaraViz, SpaceRenderer, make_plot_component
from mesa.visualization.components import AgentPortrayalStyle
from mesa.visualization.utils import update_counter

from model import CITY, City, Station
from roads import RoadMap

LAYOUTS = {  # list of ((x, y), ports)
    "spread": [((3, 3), 4), ((3, 7), 4), ((7, 3), 4), ((7, 7), 4)],
    "one hub": [((5, 5), 16)],
}

try:
    ROADS = RoadMap()
    ROAD_LINES = [
        (ROADS.position[a], ROADS.position[b]) for a, b in ROADS.graph.edges
    ]
except FileNotFoundError:  # run fetch_map.py to get the map
    ROADS = None

model_params = {
    "city": {
        "type": "Select",
        "value": "square",
        "values": ["square"] if ROADS is None else ["square", "real roads"],
        "label": "City",
    },
    "layout": {
        "type": "Select",
        "value": "spread",
        "values": list(LAYOUTS),
        "label": "Layout",
    },
    "drivers_per_hour": {
        "type": "SliderInt",
        "value": 35,
        "label": "Riders an hour",
        "min": 10,
        "max": 50,
        "step": 1,
    },
    "app_share": {
        "type": "SliderFloat",
        "value": 0.0,
        "label": "Share of riders with the app",
        "min": 0.0,
        "max": 1.0,
        "step": 0.05,
    },
    "rng": {"type": "InputText", "value": 42, "label": "Random seed"},
}


def create_model(
    city="square", layout="spread", drivers_per_hour=35, app_share=0.0, rng=42
):
    roads = ROADS if city == "real roads" else None
    stations = LAYOUTS[layout]
    if roads is not None:  # same relative places on the bigger map
        stations = [
            ((x / CITY * roads.width, y / CITY * roads.height), ports)
            for (x, y), ports in stations
        ]
    return City(
        stations,
        drivers_per_hour=drivers_per_hour,
        app_share=app_share,
        rng=int(rng),
        roads=roads,
    )


def portrayal(agent):
    if isinstance(agent, Station):
        colour = "tab:red" if agent.queue else "tab:green"
        return AgentPortrayalStyle(color=colour, marker="s", size=300, zorder=2)
    return AgentPortrayalStyle(color="tab:blue", size=20, zorder=3)


def create_renderer(model):
    def label_stations(ax):
        for station in model.stations:
            busy = station.ports - station.free_ports
            ax.annotate(
                f"{busy}/{station.ports} busy\n{len(station.queue)} waiting",
                tuple(station.position),
                xytext=(0, -35),
                textcoords="offset points",
                ha="center",
            )
        if model.roads is not None:
            ax.add_collection(
                LineCollection(ROAD_LINES, colors="0.8", linewidths=0.3, zorder=0)
            )
        ax.set(xlabel="km", ylabel="km", aspect="equal")

    renderer = SpaceRenderer(model, backend="matplotlib")
    renderer.post_process = label_stations
    return renderer.setup_agents(portrayal).render()


@solara.component
def Summary(model):
    update_counter.get()
    waits = model.wait_times[False] + model.wait_times[True]
    average = f"{np.mean(waits):.1f} min" if waits else "-"
    hours, minutes = divmod(int(model.time), 60)
    solara.Markdown(
        f"**Time:** {hours:02d}:{minutes:02d}  \n"
        f"**Riders who got a port:** {len(waits)}  \n"
        f"**Average wait:** {average}"
    )


page = SolaraViz(
    create_model,
    create_renderer,
    components=[(Summary, 0), make_plot_component("Waiting")],
    model_params=model_params,
    name="Scooter charging",
)
page  # noqa
