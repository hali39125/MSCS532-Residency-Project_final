# Phase 3 — RideLink rollback and optimization
Python 3.10+; standard library only. Run from this folder:

```sh
python3 -m unittest -v
python3 profile_versions.py
python3 benchmark.py
python3 benchmark_naive.py
```

`phase2_baseline.py` is the unchanged Phase 2 implementation; `rollback.py` adds undo before optimization; `optimized.py` is the final engine. `workload.py` generates seed-532 inputs. Saved evidence: `before_profile.txt`, `profiles.txt`, `benchmark_results.txt`, `naive_results.txt`, `test_results.txt`. See `Optimization_Notes.md` for assumptions, measurements and AI usage. Timings exclude registration and vary by machine. Phase 2 cannot perform rollback, so compare forward timings separately.

