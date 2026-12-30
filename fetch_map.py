"""Download roads and mapped EV chargers for part of Bangalore.

Map data (c) OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright
"""

import json
import pathlib
import urllib.parse
import urllib.request

# south, west, north, east: Koramangala, HSR Layout and Indiranagar
AREA = "12.895,77.600,12.990,77.660"
ROADS = "motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street"

QUERY = f"""
[out:json][timeout:120];
way["highway"~"^({ROADS})(_link)?$"]({AREA});
(._;>;);
out body;
nwr["amenity"="charging_station"]({AREA});
out center;
"""

request = urllib.request.Request(
    "https://overpass-api.de/api/interpreter",
    data=urllib.parse.urlencode({"data": QUERY}).encode(),
    headers={"User-Agent": "ev-charging-model"},
)
with urllib.request.urlopen(request, timeout=180) as response:
    data = json.load(response)

path = pathlib.Path(__file__).with_name("bangalore_osm.json")
path.write_text(json.dumps(data))

elements = data["elements"]
roads = [e for e in elements if e["type"] == "way" and "highway" in e.get("tags", {})]
chargers = [e for e in elements if e.get("tags", {}).get("amenity") == "charging_station"]
print(f"{len(roads)} roads, {len(chargers)} mapped chargers, {path.stat().st_size / 1e6:.1f} MB")
for c in chargers:
    tags = c["tags"]
    print(" ", tags.get("name") or tags.get("operator") or "(no name)", "| capacity:", tags.get("capacity", "?"))
