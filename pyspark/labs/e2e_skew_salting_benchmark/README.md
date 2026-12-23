# E2E Project 3: Spark Join Skew Salting & AQE Benchmark

Demonstrates how **hot-key skew** creates straggler tasks (1 overloaded core vs 63 idle cores) and compares naive hash partitioning vs **key salting** and **isolated broadcast**.

```mermaid
flowchart TD
  Raw["Skewed Fact Table (80% key='NULL')"] --> Naive["Naive Hash Join: 1 Straggler Task (OOM Risk)"]
  Raw --> Salt["Salted Key (0..N-1): Balanced Across N Tasks"]
  Raw --> Iso["Split Hot Key + Broadcast Dim: Zero Shuffle for Hot Key"]
```

## Run Local Verification (Zero Dependencies)
```bash
python3 pyspark/tests/test_e2e_projects.py
```
