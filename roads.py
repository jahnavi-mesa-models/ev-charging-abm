"""The real roads of part of Bangalore, from the file that fetch_map.py downloads.

Map data (c) OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright
"""

import json
import math
import pathlib

import networkx as nx
import numpy as np


class RoadMap:
    """Junctions and road pieces as a directed graph, so one-way streets count."""

    def __init__(self, path=pathlib.Path(__file__).with_name("bangalore_osm.json")):
        elements = json.loads(pathlib.Path(path).read_text())["elements"]
        latlon = {e["id"]: (e["lat"], e["lon"]) for e in elements if e["type"] == "node"}

        graph = nx.DiGraph()
        for way in elements:
            tags = way.get("tags", {})
            if way["type"] != "way" or "highway" not in tags:
                continue
            nodes = way["nodes"]
            oneway = tags.get("oneway")
            if oneway == "-1":
                nodes = nodes[::-1]
            one_way = oneway in ("yes", "-1") or tags.get("junction") == "roundabout"
            graph.add_edges_from(zip(nodes, nodes[1:]))
            if not one_way:
                graph.add_edges_from(zip(nodes[1:], nodes))
        # keep the part where every junction can reach every other one
        graph = graph.subgraph(max(nx.strongly_connected_components(graph), key=len))
        self.graph = nx.DiGraph(graph)

        # positions in km from the south west corner
        self.ids = list(self.graph)
        south = min(latlon[n][0] for n in self.ids)
        west = min(latlon[n][1] for n in self.ids)
        east_km = 111.32 * math.cos(math.radians(south))
        self.position = {
            n: ((latlon[n][1] - west) * east_km, (latlon[n][0] - south) * 110.57)
            for n in self.ids
        }
        self.points = np.array([self.position[n] for n in self.ids])
        self.width, self.height = self.points.max(axis=0)
        for a, b, data in self.graph.edges(data=True):
            data["km"] = math.dist(self.position[a], self.position[b])
        self._routes = {}
        self._junction = {self.position[n]: n for n in self.ids}

    def nearest(self, point):
        """The junction closest to a point."""
        # riders and stations are already on a junction, so look that up first
        node = self._junction.get((point[0], point[1]))
        if node is not None:
            return node
        return self.ids[((self.points - point) ** 2).sum(axis=1).argmin()]

    def route(self, start, end):
        """The length in km and the junctions of the shortest way from start to end."""
        if end not in self._routes:
            # search backwards from the destination once, for every start
            self._routes[end] = nx.single_source_dijkstra(
                self.graph.reverse(copy=False), end, weight="km"
            )
        km, paths = self._routes[end]
        return km[start], paths[start][::-1]
