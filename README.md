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

## Limits

- Demand is made up. The 20 minute charge and 20 km/h speed are rough assumptions, not measurements.
- The city is a square grid. Real Bangalore roads are downloaded but not used yet.
- There is no traffic.
- The app sees who is at a station now, not who is already riding there.
- Riders still queuing at midnight are not counted, so the real waits are likely longer.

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
