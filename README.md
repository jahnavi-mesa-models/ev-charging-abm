# Electric scooter charging queues: an agent-based model

**Question:** where should public fast chargers go, and how much does it help if riders can see waiting times in an app?

Built with [Mesa](https://github.com/mesa/mesa).

## How it works

- **Riders** appear at random times, 60% of them around the city centre. Each picks a station, rides there, queues, charges and leaves.
  - Without the app, a rider goes to the nearest station.
  - With the app, a rider picks the station with the shortest ride plus expected wait.
- **Stations** have a few ports and one queue, first come, first served.
- **The city** is a 10 x 10 km square with grid-like streets. One time unit is one minute.

## Results

16 ports, either as four stations with 4 ports each ("spread") or as one hub in the centre. A charge takes 20 minutes on average and scooters ride at 20 km/h. Each number is the average drive plus wait in minutes over 20 one-day runs.

| Riders an hour | Spread, no app | Spread, 25% have the app | Spread, all have the app | One hub |
|---:|---:|---:|---:|---:|
| 20 | 7.7 | 7.6 | 7.5 | 10.2 |
| 28 | 9.9 | 9.2 | 8.7 | 10.4 |
| 35 | 15.4 | 12.7 | 11.5 | 11.1 |
| 42 | 30.2 | 20.7 | 19.3 | 15.4 |

- **The better layout depends on demand.** When it is quiet, spread stations win because the ride is shorter. When it is busy, the hub wins because everyone shares one queue.
- **The app matters mainly when it is busy.** It saves 0.2 minutes at 20 riders an hour and about 11 minutes at 42.
- **A quarter of riders with the app** already gives most of that saving.

## On real roads

The same question with riders on the streets of Koramangala, HSR Layout and Indiranagar, one-way streets included (`run_roads.py`). The stations are at the same relative places on an 8.5 x 11.6 km map.

| Riders an hour | Spread, no app | Spread, 25% have the app | Spread, all have the app | One hub |
|---:|---:|---:|---:|---:|
| 20 | 9.7 | 9.4 | 9.2 | 11.5 |
| 28 | 14.1 | 11.7 | 10.8 | 11.6 |
| 35 | 27.3 | 16.3 | 14.1 | 12.3 |
| 42 | 61.7 | 26.8 | 22.4 | 16.5 |

The main results hold: spread stations are better when it is quiet, the hub when it is busy, and the app helps most under load. Waits without the app grow much faster than in the square city. The map is also a different size and shape, so the two tables can't be compared minute by minute.

## Batteries

A second, separate model (`batteries.py`): 100 delivery riders who keep riding in the square city. The battery drains while they ride. At 20% a rider goes to the nearest of four stations and charges to 80%. A full battery lasts 4 hours and a charger adds 3% a minute; both are made up.

One 12 hour run for each number of ports:

| Ports per station | Charges | Share of time queuing |
|---:|---:|---:|
| 2 | 256 | 29.1% |
| 4 | 379 | 2.1% |
| 8 | 392 | 0.0% |

Two ports are too few, and going from 4 to 8 adds little.

## Limits

- Demand is made up. The 20 minute charge and 20 km/h speed are rough assumptions, not measurements.
- Station places are chosen by hand. The mapped chargers are not used yet.
- There is no traffic.
- The app sees who is at a station now, not who is already riding there.
- Riders still queuing at midnight are not counted, so the real waits are likely longer.

## Run it

Needs Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv -r requirements.txt
.venv/bin/python run.py
.venv/bin/python run_batteries.py
```

For the real roads, download the map data first:

```bash
.venv/bin/python fetch_map.py
.venv/bin/python run_roads.py
```

To watch it in the dashboard, run this. Choose "real roads" under City and press Reset.

```bash
.venv/bin/solara run app.py
```

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.

## AI use

I built this with help from an AI assistant, which wrote much of the first version of the code and this README.
