## ADDED Requirements

### Requirement: Production Gateway Isolation
Audit access to `127.0.0.1:8787` SHALL be read-only, and benchmark workers SHALL use separate ports, processes, configuration, cache, memory, and state paths.

#### Scenario: Live audit runs
- **WHEN** the collector queries `/dashboard`, `/stats`, or `/metrics`
- **THEN** it uses read-only requests without reset or mutation endpoints
- **AND** the running gateway process identity and start time remain unchanged

#### Scenario: Benchmark arm starts Headroom
- **WHEN** a Headroom experiment process launches
- **THEN** it refuses port 8787 and the production state directory
- **AND** records its isolated port and state path in the run manifest

### Requirement: Timer and Overlap Control
Measured blocks and daily closures SHALL run through user-level service/timer units with a single-instance lock and explicit environment file permissions.

#### Scenario: Timer fires during an active block
- **WHEN** the overlap lock is already held
- **THEN** the new invocation exits without executing cells
- **AND** records an overlap event without changing the active worker

### Requirement: Watchdog Health Contract
The watchdog SHALL verify heartbeat freshness, process ownership, schedule progress, manifest validity, disk/RAM thresholds, and exact stop time without operating on unrelated processes.

#### Scenario: Worker heartbeat is stale
- **WHEN** heartbeat age exceeds the configured threshold
- **THEN** the watchdog marks the current cell ambiguous and does not count it
- **AND** restarts only the benchmark worker within the bounded restart budget

#### Scenario: Restart budget is exhausted
- **WHEN** two worker restarts occur in one experiment block without successful progress
- **THEN** the benchmark enters terminal safe-stop
- **AND** writes a failure manifest instead of retrying indefinitely

### Requirement: Resource and Budget Guards
The benchmark SHALL check available disk, RAM, concurrency, and configured cost budget before every block and snapshot close.

#### Scenario: Resource threshold is breached
- **WHEN** any configured minimum headroom is unavailable
- **THEN** no new measured cell starts
- **AND** the watchdog records the threshold, observation, and terminal or paused state

#### Scenario: Cost budget would be exceeded
- **WHEN** the next cell's declared maximum cost exceeds remaining budget
- **THEN** the run stops before issuing the model request
- **AND** the stop report preserves completed cells

### Requirement: Deterministic Stop Lifecycle
The benchmark SHALL stop at the exact UTC timestamp in the frozen manifest or earlier upon operator stop, secret detection, manifest drift, corrupt evidence, duplicate cell, safety/fidelity breach, resource guard, budget guard, or repeated worker failure.

#### Scenario: Scheduled end arrives
- **WHEN** current UTC time is at or beyond the frozen stop timestamp
- **THEN** no new cell starts
- **AND** an idempotent terminal manifest and final-report job are created

#### Scenario: Stop is invoked twice
- **WHEN** a terminal state already exists
- **THEN** the second stop performs no destructive action
- **AND** returns the existing terminal manifest identifier

### Requirement: Secret and Access Boundaries
Runtime evidence directories SHALL use owner-only permissions, credentials SHALL be injected by references outside version control, and logs/reports SHALL never contain raw secret values or full prompts.

#### Scenario: Credential is required
- **WHEN** a model provider needs authentication
- **THEN** the worker reads a referenced local secret at runtime
- **AND** stores only provider name and a non-reversible secret fingerprint status

### Requirement: Layered Test Gate
Implementation SHALL pass schema, unit, property, redaction, fixture, aggregation, randomization, resume, failure-injection, endpoint, timer, watchdog, and security tests before launch.

#### Scenario: Invalid token fixture is tested
- **WHEN** the fixture with saved tokens greater than original tokens is processed
- **THEN** the validator classifies it `INVALID`
- **AND** trusted aggregates remain unchanged

#### Scenario: Resume behavior is tested
- **WHEN** a worker is interrupted after request completion but before cell commit
- **THEN** recovery marks the cell ambiguous without duplicate counting or automatic paid replay

### Requirement: Manual QA Gate
Before enabling the multi-day timer, an operator-equivalent smoke test SHALL execute one complete temporary experiment block, observe generated artifacts, verify watchdog status, query the live gateway read-only, and inspect the rendered launch report.

#### Scenario: Smoke test passes
- **WHEN** the temporary block completes
- **THEN** hashes, metrics, grading, report rendering, and cleanup are observed working
- **AND** the production gateway remains healthy with the same process identity

#### Scenario: Any manual observation fails
- **WHEN** the generated artifact, timer state, watchdog, report, or gateway isolation is incorrect
- **THEN** launch remains blocked
- **AND** the defect is fixed and the full smoke gate reruns
