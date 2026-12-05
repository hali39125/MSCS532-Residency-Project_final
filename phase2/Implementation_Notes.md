# RideLink — Phase 2 implementation notes
MSCS 532 | Proof of concept

## Implementation and handoff
The inherited brief specifies a write-heavy dispatch engine. The implementation uses a dictionary of driver records and a sparse dictionary of 250-meter grid cells containing sets of available driver IDs. Each driver record holds its position, availability and current cell. The grid stores IDs, not duplicate driver records. All five mandatory operations are implemented. No design change was made: the ring search retains the original three-candidate stopping rule.

`update_location` validates the new position before mutating state. Available drivers crossing a boundary are removed from the old bucket and inserted into the new one. Unavailable drivers have their records updated without entering the index. `set_availability` synchronizes membership with availability. Empty buckets are removed. `match` searches complete square rings, filters by actual Euclidean distance, and retains the best candidate seen. `stats` scans all driver records, including unavailable drivers.

## Assumptions Log
| Ambiguity | Interpretation and rationale |
|---|---|
| City rectangle and units | Default 10,000 × 10,000 meters (40 × 40 cells); lower edges inclusive, upper edges exclusive. Invalid/nonfinite coordinates raise ValueError before mutation. |
| Registration | String IDs, initially available unless specified; duplicate IDs raise ValueError. Unknown IDs raise KeyError. |
| Ring termination | Count only available drivers within 2 km; finish each ring before stopping at three or more. Inspect at most eight rings beyond the center, which covers all cells potentially within 2 km. |
| Selection and reservation | Return the best scanned ID or None. Break distance ties lexicographically by ID. Matching does not reserve a driver; callers must set availability separately. |
| Statistics | Include all registered drivers per occupied cell and total available/unavailable counts; omit empty cells. |
| ETA | Optional road graph and Dijkstra deferred. The eta method returns straight-line distance in meters, not time. |
| Execution model | Single-threaded, in-memory PoC; no persistence, concurrency or external dependencies. |

## Complexity and known weaknesses
Registration, location updates and availability changes take expected amortized O(1) time under ordinary hashing. Matching takes expected O(B+C) time for B visited buckets and C examined IDs, with O(1) auxiliary space because it keeps a running best candidate. At most 289 cells are visited with the fixed radius. A crowded cell can force examination of all n drivers, so matching can degrade to O(n) under ordinary hashing. Hash collisions and resizing can also make individual dictionary/set operations expensive. The three-candidate rule is a heuristic, not an exact global nearest-neighbor search: a closer driver may be in an unvisited adjacent cell. This behavior is retained deliberately and tested. Statistics take expected O(n) time and O(g) output space for g occupied cells. Persistent storage is O(n+g), with each available driver indexed once. The stated latency and throughput targets are not validated by the functional tests.

## Running and testing
Use Python 3.9 or newer. From this folder run `python3 demo.py` and `python3 -m unittest -v`. No packages need installation. Ten tests passed in the development environment. They cover cell transitions, unavailable drivers, repeated availability changes, exact radius boundaries, empty matches, early stopping, ties, invalid coordinates, unknown and duplicate IDs, statistics and the distance stub. The tests check that available IDs appear exactly once in the correct bucket and unavailable IDs never appear. Run again locally before freezing the phase.

## AI Usage Appendix
Significant user prompts: “Tell me what you need to complete this” (with the Phase 2 task and rubric), followed by the complete inherited RideLink brief specifying five required operations and the update_location and match walkthrough. ChatGPT generated the Python implementation, demonstration, tests, handoff notes and walkthrough preparation.

A potential flaw in an AI-generated interpretation of the specification is treating the first three discovered candidates as proof of the globally nearest driver. The implementation instead finishes each ring, filters candidates against the exact 2 km radius, and explicitly documents that the stopping rule remains approximate. A regression test demonstrates the closer-driver-in-an-adjacent-cell counterexample. Another limitation is that functional test success does not establish the stated latency guarantees. The ETA placeholder is labeled distance rather than travel time to avoid overstating its functionality. The student should add any further prompts, actual changes and observations from their own review before submission.
