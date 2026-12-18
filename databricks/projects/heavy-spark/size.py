"""Stage arithmetic in decimal units. This makes no cloud calls."""
import argparse
from math import ceil


def estimate(shuffle_gb, tasks, workers, slots):
    if min(shuffle_gb, tasks, workers, slots) <= 0:
        raise ValueError("Use positive inputs")
    capacity = workers * slots
    waves = ceil(tasks / capacity)
    return (capacity, waves, capacity * waves - tasks, shuffle_gb * 1000 / tasks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default in [("gb", 800), ("tasks", 200), ("workers", 50),
                          ("slots", 8), ("target-mb", 250)]:
        parser.add_argument("--" + name, type=int, default=default)
    a = parser.parse_args()
    if min(vars(a).values()) <= 0:
        parser.error("Use positive integers")
    candidate = ceil(a.gb * 1000 / a.target_mb)
    print("workers tasks slots waves unused_last_wave mean_MB")
    for workers in sorted({a.workers, max(1, a.workers // 2)}, reverse=True):
        for tasks in dict.fromkeys([a.tasks, candidate]):
            capacity, waves, idle, mean = estimate(a.gb, tasks, workers, a.slots)
            print(workers, tasks, capacity, waves, idle, round(mean, 2))
