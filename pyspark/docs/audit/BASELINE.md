# Audit baseline

GitHub `main` at `9b5c40f24cda5463067cbf2b9bbadbc1afd8887c`. Repository metadata was private and active at the start of work.

The tree contained 260 files totaling 11,655,121 uncompressed bytes. The curriculum contained 119 pattern modules.

- `experiments/docs/images/dynamic_partition_pruning.png` measured 1,186,509 bytes.
- `experiments/docs/images/salting_aggregations.png` measured 712,658 bytes.
- `experiments/docs/spark_30_concepts/video_thumbnail.jpg` measured 656,419 bytes.

## Execution and source evidence

- Static pytest passed 15 tests and Ruff passed on the original main.
- With Spark 4.0.1 and Java 17, both original tests in module 012 failed with `AttributeError` on `F.try_cast`. The original module 033 failed at the same API call.
- An AST inventory found 58 executable `F.try_cast` calls across 37 modules. A second sweep compared direct `F.*` calls with Spark 4.0.1 and found five modules calling the unavailable `F.try_to_date`.
- The imported `experiments/` tree retains its own workflow and requirements. Its largest tracked asset is `experiments/docs/images/dynamic_partition_pruning.png` at 1,186,509 bytes. Packed Git history measured 732.38 MiB. A historical skew dataset includes individual Parquet blobs up to 7,869,903 bytes. The measurements describe this clone and revision.
