# Practice · Did the hotfix reach every worker?

[Guide](README.md) · Previous [Zero-day response](05-zero-day.md) · Next [Interview drills](06-interview.md)

**Scenario:** The change ticket says version 2.4.2 is live. Two workers should run the approved image. The deployment dashboard reports success. Decide whether the release owner can close the ticket.

From the repository root with Python 3.9 or newer, run the following commands. No Azure access, packages or credentials are required.

```bash
cd dataops-cicd/banking-core-infrastructure
python3 rollout.py
python3 -m unittest -v test_rollout.py
```

Expected demo output

```text
HOLD worker-2: digest mismatch
PASS inventory matches
```

1. Open [rollout.py](rollout.py). The first snapshot simulates an old worker surviving deployment. The second simulates completion.
2. Read [the four tests](test_rollout.py). Why should an empty inventory fail even if there are zero mismatches?
3. Add a third expected worker locally. Predict the new missing entry before you rerun the demo. Update both snapshots and the tests to match the expanded fleet.

**What the result proves:** At one instant the supplied replica names and digests matched the expected set. These are synthetic single-platform digests. The demo prints both outcomes and exits normally. It is not a production gate.

**What remains:** Verify that the approved digest actually contains the corrected component. Check inventory freshness, desired replica count, dormant jobs and other regions. Reconcile a synthetic statement and obtain security sign-off. For multi-platform images, map the approved image index to the correct platform manifests before comparing runtime digests.
