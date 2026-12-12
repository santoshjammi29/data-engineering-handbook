"""Independent reference model. Python standard library only."""
from collections import Counter


def apply(state, events):
    seen = {(k, v[0]): v[1:] for k, v in state.items()}
    result = state.copy()
    for key, seq, cents, deleted in events:
        payload = (cents, deleted)
        if seen.setdefault((key, seq), payload) != payload:
            raise ValueError("Conflicting sequence")
        if key not in result or seq > result[key][0]:
            result[key] = (seq, cents, deleted)
    return result


def verify():
    history = [(0, 1, 2, "A"), (0, 2, 3, "B")]
    counts = Counter()
    wrong = 0
    for i in range(100000):
        merchant = 0 if i < 90000 else 1 + i % 100
        day = 1 + i % 2
        candidates = [r for r in history if r[0] == merchant]
        wrong += max(1, len(candidates))
        matches = [r[3] for r in candidates if r[1] <= day < r[2]]
        assert len(matches) <= 1
        counts.update(matches or ["unknown"])
    assert wrong == 190000
    assert counts == {"A": 45000, "B": 45000, "unknown": 10000}
    print("Cents before and after correction:", wrong * 100, sum(counts.values()) * 100)
    batch = [(1, 1, 100, False), (1, 2, 125, False), (1, 2, 125, False),
             (2, 1, 200, False), (2, 2, 0, True)]
    state = apply({}, batch)
    assert state == {1: (2, 125, False), 2: (2, 0, True)}
    assert apply({}, reversed(batch)) == apply(state, batch) == state
    assert apply(state, [(2, 1, 200, False)]) == state
    for initial, events in [(state, [(1, 2, 999, False)]),
                            ({}, batch + [(1, 2, 999, False)])]:
        try:
            apply(initial, events)
        except ValueError:
            continue
        raise AssertionError("Conflict accepted")
    print("Replay, reverse order, late arrival and both conflict checks passed")


if __name__ == "__main__":
    verify()
