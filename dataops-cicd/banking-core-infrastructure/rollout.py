"""Compare a synthetic inventory snapshot to the approved single-platform image."""

APPROVED = "sha256:" + "b" * 64
OLD = "sha256:" + "a" * 64
EXPECTED = {"worker-1", "worker-2"}


def discrepancies(observed):
    """Report missing, unexpected and outdated replicas separately."""
    issues = []
    for name in sorted(EXPECTED | set(observed)):
        if name not in observed:
            issues.append(f"{name}: missing")
        elif name not in EXPECTED:
            issues.append(f"{name}: unexpected")
        elif observed[name] != APPROVED:
            issues.append(f"{name}: digest mismatch")
    return issues


if __name__ == "__main__":
    for second in (OLD, APPROVED):
        snapshot = {"worker-1": APPROVED, "worker-2": second}
        errors = discrepancies(snapshot)
        print("HOLD " + ", ".join(errors) if errors else "PASS inventory matches")
