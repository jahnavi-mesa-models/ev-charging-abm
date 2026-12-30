# EV charging queues: an agent-based model

**Question:** if only some drivers can see waiting times in an app, how much does that shorten the wait for everyone?

Built with [Mesa](https://github.com/mesa/mesa).

## How it works

- **Drivers** appear at random times, 60% of them around the city centre. Each picks a station, drives there, queues, charges and leaves.
  - Without the app, a driver goes to the nearest station.
  - With the app, a driver picks the station with the shortest drive plus expected wait.
- **Stations** have a few ports and one queue, first come, first served.
- **The city** is a 10 x 10 km square with grid-like streets. One time unit is one minute.

## Results

Four stations with 4 ports each, 28 drivers an hour, a 30 minute average charge. Each row is the average of 20 one-day runs. Times are drive plus wait, in minutes.

| Drivers with the app | Everyone | With app | Without app |
|---:|---:|---:|---:|
| 0% | 34.4 | - | 34.4 |
| 10% | 27.0 | 13.9 | 28.4 |
| 25% | 21.8 | 15.6 | 23.8 |
| 50% | 18.5 | 16.8 | 20.3 |
| 75% | 17.9 | 17.4 | 19.1 |
| 100% | 17.6 | 17.6 | - |

- A few app users help a lot, including the drivers who don't have it.
- Past 50%, more app users add little.
- One central hub with all 16 ports still does better (13.8), because everyone shares one queue.

## Limits

- The demand, speed and charging time are made up, not measured.
- The city is a square grid. Real Bangalore roads are downloaded but not used yet.
- There is no traffic.
- The app sees who is at a station now, not who is already driving there.
- Drivers still queuing at midnight are not counted, so the real waits are likely longer.

## Run it

Needs Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv -r requirements.txt
.venv/bin/python run.py
```

To download the map data for Koramangala, HSR Layout and Indiranagar:

```bash
.venv/bin/python fetch_map.py
```

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.

## AI use

I built this with help from an AI assistant, which wrote much of the first version of the code and this README.
