## 1. Evidence Schemas and Isolation

- [ ] 1.1 Add versioned schemas for lineage rows, audit observations, benchmark manifests, cells, grades, snapshots, daily aggregates, and terminal states.
- [ ] 1.2 Add repository ignore rules and owner-only runtime directory creation for sensitive raw evidence, temporary files, local HMAC key, credentials, and benchmark state.
- [ ] 1.3 Add an isolated test configuration that rejects port 8787 and every production Headroom state path.
- [ ] 1.4 Add redacted fixtures for valid, missing, partial, zero-denominator, negative, and `tokens_saved > input_tokens_original` records.

## 2. Read-Only Data-Lineage Audit

- [ ] 2.1 Implement a streaming read-only collector for copied JSONL data with source byte count, SHA-256, timestamps, parse-error counts, and no source writes.
- [ ] 2.2 Implement read-only capture and normalization for `/stats`, `/metrics`, dashboard-visible fields, and installed/source revision metadata.
- [ ] 2.3 Create the metric-lineage registry for request count, token, savings, cost, latency, error, model, CLI filtering, cache, and time-window fields.
- [ ] 2.4 Implement truth-state and invariant validation without presentation-time clamping or implicit population mixing.
- [ ] 2.5 Implement reconciliation by source population, unit, window, reset boundary, and tolerance, with visible valid/invalid/missing coverage.
- [ ] 2.6 Generate a reproducible redacted data-truth audit report that separates measured, derived, estimated, unavailable, and invalid values.

## 3. Root Cause and Safe-Fix Gate

- [ ] 3.1 Reproduce the impossible savings record through the installed-version and current-source derivation paths using immutable fixtures.
- [ ] 3.2 Add a list-typed OpenAI Responses `body.input` fixture proving item-shape-complete original token counting and finalizer consistency.
- [ ] 3.3 Trace the first divergence across request outcome, logger, durable ledger, runtime aggregate, `/stats`, Prometheus export, and dashboard template.
- [ ] 3.4 Record that 0.32 removes WebSocket duplicate logs but retains the list-input/finalizer P0, and separate duplicate suppression from the data-truth fix.
- [ ] 3.5 Add failing invariant and endpoint regression tests bound to the isolated root cause.
- [ ] 3.6 Apply a minimal source fix only if one boundary is isolated and all fix-gate tests prove the behavior; do not edit historical logs.
- [ ] 3.7 Otherwise emit an implementation handoff naming the failing fixture, affected revisions, first divergence, candidate files, and next proof required.
- [ ] 3.8 Verify invalid-record quarantine/redaction and dashboard/report fail-closed coverage without destructive history edits.

## 4. Alternative Selection and Frozen Manifest

- [ ] 4.1 Build a current primary-source candidate inventory with URLs, observation timestamps, retrieved-byte hashes, version, license, privacy, maintenance, compatibility, and operating evidence.
- [ ] 4.2 Score eligibility and select exactly three strongest local/self-hosted alternatives; document exclusions and freeze candidate revisions.
- [ ] 4.3 Define the uncompressed control and byte-identical task corpus with stable task and rubric identifiers and content hashes.
- [ ] 4.4 Freeze model, agent, tools, reasoning, temperature, budgets, timeout, hardware, network, concurrency, warm-up, repetition, pricing, and grading settings.
- [ ] 4.5 Generate and sign off the immutable benchmark manifest with exact UTC launch/stop timestamps and a duration of at least 72 hours.

## 5. Controlled Benchmark Harness

- [ ] 5.1 Implement a common arm adapter that records incompatibility instead of silently changing task inputs or tool capabilities.
- [ ] 5.2 Implement isolated per-arm ports, processes, cache, memory namespaces, and state directories.
- [ ] 5.3 Generate a deterministic blocked randomization schedule with balanced first positions from the frozen seed.
- [ ] 5.4 Implement excluded warm-ups and at least three measured repetitions per task/model/arm cell per UTC day.
- [ ] 5.5 Implement stable cell identifiers, atomic completion markers, duplicate rejection, and ambiguous-cell recovery without automatic paid replay.
- [ ] 5.6 Record component revisions and refuse measured execution on manifest, model, task, grader, or compressor drift.

## 6. Quality, Fidelity, and Tool Grading

- [ ] 6.1 Implement deterministic task-success assertions, required-constraint checks, prohibited-claim checks, and expected tool-effect verification.
- [ ] 6.2 Implement blinded semantic-fidelity grading using the frozen rubric and arm-neutral inputs.
- [ ] 6.3 Record lost constraints and unsupported claims with stable identifiers and redacted evidence references.
- [ ] 6.4 Record tool-call selection, arguments hash, execution status, and expected side effects without exposing tool secrets.
- [ ] 6.5 Add a nonce-based memory freshness and cross-arm isolation probe with correctness and age measurements.

## 7. Usage, Cost, Latency, and Operations Metrics

- [ ] 7.1 Capture authoritative provider input/output usage as measured fields and tokenizer fallback as separate estimated fields.
- [ ] 7.2 Capture monotonic end-to-end, compressor, tool, and first-token latency plus retry, timeout, and terminal error states.
- [ ] 7.3 Capture actual provider cost only from authoritative usage/billing evidence and derive separately labeled estimates from the frozen price table.
- [ ] 7.4 Compute per-arm/model/day sample counts, p50/p95 latency, task success, fidelity, tool success, hallucinations, errors, compression, tokens, and cost.
- [ ] 7.5 Capture privacy events and operating burden including setup time, services, interventions, recovery events, disk, RAM, and peak process use.

## 8. Immutable Evidence Ledger

- [ ] 8.1 Implement schema validation, fsync, SHA-256 generation, and atomic rename into content-addressed run directories.
- [ ] 8.2 Implement immutable correction records that reference superseded hashes instead of overwriting prior snapshots.
- [ ] 8.3 Implement hash-chained daily manifests with file paths, bytes, hashes, schema, revisions, redaction version, interval, and previous-manifest hash.
- [ ] 8.4 Implement allowlist redaction and locally keyed HMAC pseudonyms; reject raw prompts, completions, identifiers, account data, and secret values from publication staging.
- [ ] 8.5 Implement deterministic derivation commands and byte-stable normalized report-data output from validated manifests.
- [ ] 8.6 Implement daily UTC closure so later cells cannot mutate a closed day's snapshot or aggregate.

## 9. Timer, Watchdog, and Stop Lifecycle

- [ ] 9.1 Add user-level benchmark worker, timer, daily snapshot timer, and watchdog unit templates with a single-instance lock.
- [ ] 9.2 Add heartbeat, process-ownership, schedule-progress, manifest, disk, RAM, concurrency, and cost-budget checks.
- [ ] 9.3 Limit watchdog recovery to the benchmark worker and two restarts per block; never reset, restart, or kill the `:8787` gateway.
- [ ] 9.4 Implement idempotent terminal stop for scheduled end, operator stop, secret detection, drift, corrupt evidence, duplicates, safety/fidelity breach, resources, budget, and repeated failure.
- [ ] 9.5 Emit a terminal manifest and final-report job exactly once while preserving all completed immutable cells.

## 10. Automated Validation

- [ ] 10.1 Add schema and unit tests for every truth state, formula, zero denominator, invalid row, and population-separation rule.
- [ ] 10.2 Add property tests proving `0 <= saved <= original`, exact aggregate reconciliation, deterministic randomization, unique cell IDs, and hash-chain integrity.
- [ ] 10.3 Add redaction and secret-scan tests with canary credentials, prompt markers, raw IDs, and nested error payloads.
- [ ] 10.4 Add integration tests for collector-to-audit, worker-to-snapshot, snapshot-to-daily-report, and final winner derivation.
- [ ] 10.5 Add failure-injection tests for partial writes, disk guard, stale heartbeat, worker crash, ambiguous completion, duplicate timer, drift, and exhausted restart budget.
- [ ] 10.6 Add endpoint tests for fail-closed headline behavior and compatibility tests for unaffected statistics fields.
- [ ] 10.7 Run targeted tests, full relevant suite, lint, typecheck/static analysis, OpenSpec strict validation, and a repository secret scan.

## 11. Dry Run and Manual QA

- [ ] 11.1 Execute one full temporary experiment block across all arms/control with non-production state and validate every raw, grade, manifest, and report artifact.
- [ ] 11.2 Interrupt and resume a dry-run worker to observe ambiguous-cell handling and prove no duplicate counting or paid replay.
- [ ] 11.3 Exercise watchdog failure recovery and exact stop behavior while proving it targets only benchmark-owned processes.
- [ ] 11.4 Query the live `:8787` dashboard, `/stats`, and `/metrics` read-only before and after the dry run and verify unchanged process identity and health.
- [ ] 11.5 Render and inspect the launch report, timer state, manifest hashes, data-quality warning, and exact UTC stop timestamp through the user-facing surface.

## 12. Launch, Daily Operation, and Verified Publication

- [ ] 12.1 Generate the launch report with environment, exact commands, audit/fix decision, alternatives, manifest hash, dry-run proof, timers, start/stop, security checks, and untested items.
- [ ] 12.2 Install and enable only the benchmark user units after every automated and manual launch gate passes.
- [ ] 12.3 Verify the first measured cell, heartbeat, watchdog, immutable snapshot, daily schedule, and terminal stop timer; record `BENCHMARK_RUNNING_VERIFIED`.
- [ ] 12.4 Generate and validate one immutable redacted report and machine-readable aggregate for each UTC day.
- [ ] 12.5 At terminal stop, validate minimum coverage and compute eligibility, overall winner, model-class winners, or truthful `NO_SAFE_WINNER` using the frozen rule.
- [ ] 12.6 Secret-scan and commit only redacted reports, manifests, schemas, fixtures, and proofs; keep sensitive raw evidence local.
- [ ] 12.7 Push to an authorized user fork, read back immutable commit-bound bytes and SHA-256, and capture screenshot QA before publishing any pointer.
