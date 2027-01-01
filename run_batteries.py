"""How many ports do delivery riders need? 100 riders, 4 stations, 12 hours."""

from batteries import Fleet

print("ports per station | charges | share of time queuing | flat batteries")
for ports in (2, 4, 8):
    model = Fleet(riders=100, ports=ports)
    model.run_for(12 * 60)
    model.stop()
    states = model.data_recorder.datasets["rider"].to_pandas()
    print(
        f"{ports:>17} | {sum(r.charges for r in model.riders):>7} | "
        f"{(states['state'] == 'queuing').mean():>21.1%} | "
        f"{sum(r.flat for r in model.riders):>14}"
    )
