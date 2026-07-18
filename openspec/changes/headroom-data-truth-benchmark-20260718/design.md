## Context

The running Headroom 0.31.0 gateway on `127.0.0.1:8787` is healthy, but its headline compression summary is not trustworthy. A read-only observation found `avg_compression_pct` above 3200%, `best_compression_pct=754100`, and `best_detail=3 -> 0 tokens`. A scan of the append-only runtime ledger found 4,754 records where `tokens_saved > input_tokens_original`, including `original=3`, `optimized=0`, and `saved=22623`. The separately derived cost view reported approximately 5.3% / USD 192.70 proxy-compression savings. These fields differ in source, unit, denominator, scope, and estimation method and therefore cannot be combined as one savings claim.

The audited P0 is more specific than a presentation defect: 0.31 counts list-typed OpenAI Responses `body.input` as only three tokens while the item-aware compressor records the actual unit savings; the finalizer then clamps optimized tokens to zero and trusts the inconsistent triple. That produces `saved > original` and the observed 754,100% headline. Upstream 0.32 removes duplicate WebSocket logs but retains this list-input/finalizer defect, so duplicate suppression alone is not a fix. The upstream code also has multiple reporting paths: per-request logs, runtime Prometheus counters, durable savings aggregates, `/stats` session summaries, cost estimates, CLI filtering estimates, and dashboard rendering. The implementation must establish lineage and invariants before selecting a source fix. It must inspect the existing gateway read-only and run all mutation or benchmark work in isolated processes with separate state.

The benchmark must compare Headroom with three evidence-selected local/self-hosted alternatives over multiple days. Results must be comparable across arms, reproducible, privacy-preserving, and recoverable after interruption. The long-run final result is outside the initial launch milestone, but the launch report, immutable daily evidence, watchdog, and exact stop timestamp are part of the implementation contract.

## Goals / Non-Goals

**Goals:**

- Trace every published metric from raw observation through formula and aggregation to dashboard presentation.
- Enforce mathematically valid token accounting and explicitly label measured, derived, estimated, unavailable, and invalid data.
- Isolate the defect and permit a minimal source fix only after fixture reproduction and compatibility tests.
- Compare four compressor arms plus an uncompressed control under identical, randomized, repeated workloads.
- Capture task quality, semantic fidelity, tool behavior, tokens, cost, latency, errors, compression, memory freshness, privacy, and operating burden.
- Produce atomic, immutable, hash-addressed daily snapshots and reproducible reports.
- Launch and supervise the run with a user-level timer/watchdog and deterministic stop conditions.
- Verify the implementation without restarting, killing, resetting, or reconfiguring the existing `:8787` gateway.

**Non-Goals:**

- Rewriting, deleting, normalizing, or backfilling historical runtime logs in place.
- Treating CLI filtering, cache savings, estimated list-price savings, and measured proxy token reduction as interchangeable.
- Publishing raw prompts, completions, request identifiers, credentials, provider account data, or unrelated memory contents.
- Selecting alternatives by reputation alone or adding a hosted-only compressor that cannot satisfy the local/privacy boundary.
- Tuning a compressor per task after the experiment begins.
- Managing Grok, Soniox, Matrix, proxychecker, or unrelated Paperclip systems.
- Changing the product during this OpenSpec milestone.

## Decisions

### 1. Use a versioned metric-lineage registry

The audit will define one registry row per externally visible metric. Each row records the display name, source file or endpoint, source fields, formula, unit, population, aggregation window, reset semantics, freshness, truth state, and reproduction command. The registry is the only input accepted by report and dashboard adapters.

Alternative considered: reconcile only the current headline fields. Rejected because the same ambiguity can recur in request counts, costs, cache totals, time windows, and persistent versus runtime counters.

### 2. Make token accounting fail closed

For a measured compression event, token counting must traverse every supported request input shape, including list-typed OpenAI Responses `body.input`, before the canonical relationship is evaluated:

```text
original >= 0
optimized >= 0
0 <= saved <= original
saved = original - optimized
optimized = original - saved
savings_percent = 100 * saved / original, when original > 0
```

When `original == 0`, the percentage is unavailable rather than inferred. A record that violates the relationship remains in the immutable source snapshot but is quarantined from trusted derivations, classified `INVALID`, redacted for audit publication, excluded from trusted aggregate numerators and denominators, and counted in a visible quality summary. Missing fields are not silently reconstructed unless the registry declares the result `DERIVED` and records the derivation.

Alternative considered: clamp impossible values at presentation time. Rejected because clamping hides source defects and prevents exact reconciliation.

### 3. Separate metric families and claim strength

The audit and reports keep these families distinct:

- proxy input-token reduction measured per request;
- provider-reported input/output token usage;
- CLI filtering tokens avoided;
- cache effects;
- counterfactual/output-shaping estimates;
- list-price cost estimates;
- actual billed cost when an authoritative usage source is available.

Each value carries one of `MEASURED`, `DERIVED`, `ESTIMATED`, `UNAVAILABLE`, or `INVALID`. Headline publication accepts only reconciled `MEASURED` or `DERIVED` values. Estimated values are displayed separately with assumptions.

### 4. Gate any source fix on isolated proof

The implementation first copies a minimal redacted invalid record into a test fixture and reproduces the divergence on the target source revision. It traces the value through ingestion, request outcome, logger, aggregate, endpoint, and template. A source fix is allowed only when one producer or formula is isolated, historical data stays untouched, and the changed behavior passes invariant, regression, endpoint, and compatibility tests. Otherwise the audit emits a handoff naming the first divergent boundary, affected versions, exact failing fixture, and candidate files.

Alternative considered: repair the runtime JSONL. Rejected because it destroys evidence and cannot correct already exported or independently aggregated values.

### 5. Freeze a benchmark manifest before launch

The manifest records compressor identities and revisions, three-alternative selection evidence, uncompressed control, tasks and hashes, model IDs/revisions, agent and tool versions, prompts or prompt hashes, temperature/reasoning settings, budgets, timeouts, hardware, OS, network policy, concurrency, warm-up policy, random seed, repetitions, pricing snapshot, grading rules, and launch/end timestamps. The manifest hash is embedded into every run record.

The three alternatives are selected by a scored primary-source review of local/self-hosted deployability, license, privacy boundary, maintenance/release activity, model/tool compatibility, deterministic configuration, observability, and operational feasibility. Candidate names are frozen only after the evidence table is complete; no candidate may be swapped mid-run.

### 6. Use blocked, seeded randomization with repeated cells

Each experiment cell is `(day, task, model, repetition, arm)`. Every cell runs once for each of four compressor arms and the uncompressed control. A seeded permutation randomizes arm order inside blocks while balancing first-position counts. One warm-up per arm/model is excluded, followed by at least three measured repetitions per cell per day. Concurrency is fixed and resource isolation prevents one arm from inheriting another arm's caches or memory.

Alternative considered: run all Headroom trials before all competitor trials. Rejected because temporal load, provider state, and cache drift would confound arm effects.

### 7. Grade quality before efficiency

Each task has machine-checkable success criteria, required constraints, prohibited claims, expected tool effects, and a semantic rubric fixed before launch. Deterministic checks are primary. A blind secondary grader receives redacted outputs without arm identity. The ledger records task success, semantic-fidelity score, lost constraints, tool-call success, unsupported claims/hallucinations, and grader evidence. Efficiency gains never compensate for a failed safety or fidelity gate.

### 8. Separate observed usage, derived cost, and actual cost

Input/output tokens come from authoritative provider response usage when available; tokenizer estimates are separately labeled. Latency is measured monotonic end-to-end and by compressor overhead. Actual cost uses an authoritative provider account/usage export when available. Otherwise `actual_cost` is `UNAVAILABLE`, while a derived cost uses a versioned price table and is labeled `ESTIMATED`. Reports include p50/p95, error rate, retries, compression ratio, and confidence/sample counts.

### 9. Store evidence atomically and immutably

Each run writes to a temporary directory, validates its schema, fsyncs files, then atomically renames to a content-addressed run directory. Daily manifests list relative path, byte count, SHA-256, schema version, source timestamp, and previous-manifest hash. Published raw files are never overwritten. Corrections create a new snapshot referring to the superseded hash. Sensitive raw data remains local with restrictive permissions; Git receives only redacted aggregates, schemas, manifests, reports, and non-sensitive fixtures.

### 10. Use a dedicated timer/watchdog boundary

The benchmark runs under user-level service/timer units with an overlap lock. The worker, state directory, ports, cache, and memory stores are independent from the running gateway. The watchdog verifies heartbeat age, manifest progress, disk/RAM thresholds, process ownership, and scheduled end. It may restart only the benchmark worker, at most twice per experiment block. It never calls the gateway reset/restart endpoints and never kills the `:8787` process.

### 11. Predeclare stop and winner rules

The launch configuration contains an exact UTC stop timestamp at least 72 hours after the first measured block. Immediate safe-stop conditions include secret detection, corrupt/unverifiable snapshots, disk or memory guard breach, model/manifest drift, fidelity safety breach, duplicate cell execution, repeated worker failure, or operator stop. Stop is idempotent and writes a terminal manifest.

An arm is winner-eligible only when it passes task-success, semantic-fidelity, lost-constraint, hallucination, privacy, and minimum-sample gates. Among eligible arms, the overall winner is selected lexicographically by task success, semantic fidelity, actual/estimated cost saving, p95 latency, error rate, and operations burden using predeclared tolerances. Model-class winners use the same rule. If no arm is eligible, the truthful outcome is `NO_SAFE_WINNER`; the system never promotes an unsafe arm to satisfy formatting.

## Data Flow

```text
read-only runtime sources        isolated benchmark arms
  JSONL /stats /metrics             tasks + fixed manifest
         |                                  |
         v                                  v
  lineage collector                  per-run recorder
         |                                  |
         +--------> schema validator <------+
                           |
                           v
                 immutable local snapshot
                           |
                           v
             redactor + aggregate derivation
                           |
                           v
          launch / daily / final verified reports
```

The collector never writes to a runtime source. The benchmark recorder never uses the production gateway's state directory. The report generator reads only validated immutable snapshots and the frozen manifest.

## Risks / Trade-offs

- **Installed 0.31.0 behavior may differ from current upstream** -> record both revisions and reproduce against fixtures before attributing a root cause.
- **Invalid historical rows reduce sample coverage** -> publish valid/invalid/missing counts and coverage instead of silently filling data.
- **Provider usage fields differ by API/model** -> retain raw provider usage metadata and label tokenizer fallback as estimated.
- **Live provider drift can bias arms** -> blocked randomization, daily stratification, model revision capture, and manifest-drift stop.
- **Judge-model bias can distort fidelity** -> blind arm labels, deterministic checks first, fixed rubric, and auditable grader evidence.
- **Raw evidence can contain secrets or private prompts** -> local-only restrictive storage, field allowlist, redaction tests, HMAC pseudonyms, and pre-commit secret scans.
- **Hash immutability does not prevent local deletion** -> hash-chain daily manifests plus remote publication of redacted manifest/report bytes.
- **Timer recovery can duplicate paid calls** -> durable cell IDs, atomic completion markers, overlap lock, and no automatic replay of ambiguous cells.
- **Operational burden is partly qualitative** -> record installation time, peak resources, interventions, failure recovery, services, and manual steps from event logs.
- **Forcing a winner can hide unsafe results** -> eligibility gates and explicit `NO_SAFE_WINNER` outcome.

## Migration Plan

1. Add schemas, fixtures, and read-only lineage collector without changing runtime code.
2. Capture a redacted immutable audit snapshot from raw log copies, `/stats`, and `/metrics`; record installed and source revisions.
3. Reproduce invalid accounting and identify the first divergent producer or aggregation boundary.
4. Apply a minimal source fix only if the fix gate passes; otherwise publish the implementation handoff.
5. Validate reconciled formulas and dashboard fail-closed behavior against fixtures and an isolated proxy instance.
6. Complete and freeze the alternative evidence table and benchmark manifest.
7. Run a one-block dry run in temporary state, including failure injection, report generation, and snapshot readback.
8. Install user-level benchmark service/timer/watchdog units, record exact launch/end timestamps, and publish the verified launch report.
9. Produce immutable daily snapshots/reports until a terminal stop condition.
10. Generate the final comparison, select eligible winners, secret-scan, commit/push redacted artifacts, and verify immutable remote bytes/hashes.

Rollback removes or disables only the benchmark timer and worker units and leaves all immutable evidence in place. A product source fix is reverted through version control if its isolated regression/smoke checks fail; runtime history is never edited during rollback.

## Open Questions

There are no approval-blocking design questions for implementation. The following run-specific values must be resolved and frozen in the launch manifest before the timer is enabled: the three evidence-selected alternative revisions, model revisions and authoritative pricing timestamp, exact task corpus hash, exact launch timestamp, and exact UTC stop timestamp. Missing any of these is a launch blocker, not a reason to invent a default after data collection begins.
