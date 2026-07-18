## Why

Headroom 0.31.0 currently exposes headline compression values that conflict with raw-log invariants: thousands of records report `tokens_saved` greater than `input_tokens_original`, including a three-token input paired with 22,623 saved tokens, while the independent cost summary reports only about 5.3% savings. The dashboard must not present untrusted savings claims, and the planned multi-day comparison needs a reproducible, privacy-preserving measurement contract before any product code or long-running job is launched.

## What Changes

- Add a read-only data-lineage audit that reconciles raw JSONL records, source formulas, `/stats`, and Prometheus series by metric, unit, aggregation window, and provenance.
- Add explicit truth states (`MEASURED`, `DERIVED`, `ESTIMATED`, `UNAVAILABLE`, `INVALID`) and fail-closed publication rules for impossible or unreconciled savings values.
- Add a safe-fix decision gate: isolate and test the defect against immutable copies before changing formulas; preserve historical logs; otherwise produce an implementation handoff instead of modifying runtime data.
- Add a controlled multi-day A/B benchmark contract for Headroom and three evidence-selected local/self-hosted alternatives, with identical workloads and randomized, repeated execution.
- Add deterministic semantic-fidelity grading, constraint-loss and hallucination checks, tool-success scoring, token/cost/latency/error/compression/memory/privacy/operations measurements, and per-model plus overall winner rules.
- Add immutable daily raw/result snapshots with redaction, content hashes, manifests, provenance, and reproducible derivation commands.
- Add timer/watchdog lifecycle requirements, an exact launch/stop timestamp, bounded recovery behavior, disk/secret safety, and a verified launch report.
- Add unit, property, fixture, integration, failure-injection, security, and live smoke-test gates without restarting, killing, or mutating the running `127.0.0.1:8787` gateway.

## Capabilities

### New Capabilities

- `headroom-metric-data-truth`: Metric lineage, truth-state classification, invariant enforcement, reconciliation, and the safe source-fix decision gate.
- `compressor-benchmark-control`: Candidate selection, controlled randomized multi-day execution, grading, measurements, and winner selection.
- `benchmark-evidence-ledger`: Immutable redacted snapshots, manifests, hashes, reproducible aggregation, launch/daily/final reports, and remote-verification evidence.
- `benchmark-operations-safety`: Timer/watchdog lifecycle, privacy and secret boundaries, resource guards, failure recovery, stop conditions, and non-invasive live validation.

### Modified Capabilities

None. This upstream checkout has no existing OpenSpec capability baseline; all requirements in this change are additive.

## Impact

The future implementation may affect dashboard/statistics derivation, metric exporters, benchmark scripts, test fixtures, report generation, and user-level timer/watchdog templates. It must not rewrite historical JSONL data, expose secrets or prompt contents, bind a new public listener, alter unrelated Paperclip components, or restart/kill the existing Headroom gateway. Any source fix remains conditional on an isolated root cause and passing compatibility tests; otherwise the implementation stops at a precise handoff.
