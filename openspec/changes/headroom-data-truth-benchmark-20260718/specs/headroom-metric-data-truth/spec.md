## ADDED Requirements

### Requirement: Versioned Metric Lineage
The audit system SHALL maintain a versioned lineage record for every dashboard, `/stats`, and Prometheus metric in scope, including source fields, producer, formula, unit, population, aggregation window, reset semantics, freshness, and truth state.

#### Scenario: Metric is admitted to a report
- **WHEN** a metric is included in a launch, daily, or final report
- **THEN** its lineage record identifies an immutable source snapshot and exact derivation
- **AND** the metric's unit and time window are explicit

#### Scenario: Metric has no complete lineage
- **WHEN** a displayed field cannot be traced to a source and formula
- **THEN** the audit marks it `UNAVAILABLE` or `INVALID`
- **AND** excludes it from trusted headline claims

### Requirement: Canonical Token Accounting Invariants
The audit system SHALL count every supported request input shape completely, including list-typed OpenAI Responses `body.input`, and SHALL validate each measured compression row such that original and optimized tokens are non-negative, saved tokens equal original minus optimized, optimized tokens equal original minus saved, saved tokens are between zero and original, and percent savings use original tokens as the denominator.

#### Scenario: List-typed Responses input is counted
- **WHEN** an OpenAI Responses request carries multiple typed items in `body.input`
- **THEN** original tokens cover all token-bearing input items rather than the container length
- **AND** the finalizer derives an internally consistent original, optimized, and saved triple

#### Scenario: Valid measured row
- **WHEN** a row contains original=1000, optimized=650, and saved=350
- **THEN** the row is valid with 35% savings
- **AND** it is eligible for trusted aggregation

#### Scenario: Saved tokens exceed original tokens
- **WHEN** a row contains original=3, optimized=0, and saved=22623
- **THEN** the row is classified `INVALID`
- **AND** it is quarantined from trusted aggregation while a redacted immutable copy remains audit evidence

#### Scenario: Original tokens are zero
- **WHEN** a row has zero original tokens
- **THEN** percentage savings is `UNAVAILABLE`
- **AND** no division result is published

### Requirement: Explicit Truth-State Classification
Every audited value SHALL carry exactly one of `MEASURED`, `DERIVED`, `ESTIMATED`, `UNAVAILABLE`, or `INVALID`, with assumptions recorded for derived or estimated values.

#### Scenario: List-price cost calculation
- **WHEN** cost is calculated from token counts and a price table rather than a provider bill
- **THEN** the cost is labeled `ESTIMATED`
- **AND** the price-table revision and timestamp are recorded

#### Scenario: Actual billing evidence is absent
- **WHEN** no authoritative provider usage or bill is available
- **THEN** actual cost is `UNAVAILABLE`
- **AND** estimated cost is not relabeled as actual cost

### Requirement: Cross-Surface Reconciliation
The audit system SHALL reconcile request count, original/optimized/input/output tokens, saved tokens, compression percent, cost, errors, latency, models, and time windows across redacted raw logs, `/stats`, and `/metrics`.

#### Scenario: Surfaces agree
- **WHEN** equivalent metrics share source population, unit, window, and reset boundary
- **THEN** their values match within a predeclared numeric tolerance
- **AND** the audit records the comparison as reconciled

#### Scenario: Surfaces use different populations
- **WHEN** `/stats` combines CLI filtering with proxy compression while Prometheus measures proxy requests only
- **THEN** the audit reports separate metric families
- **AND** does not compare or sum them without an explicit derivation

### Requirement: Visible Data-Quality Coverage
The audit system SHALL publish valid, invalid, missing, partial, excluded, and total row counts for every aggregate population.

#### Scenario: Invalid historical rows exist
- **WHEN** an aggregate source contains invariant-violating records
- **THEN** the report exposes their count and fraction
- **AND** reports the trusted aggregate only from eligible rows

### Requirement: Non-Destructive Historical Evidence
The audit system SHALL read runtime logs without modifying them and SHALL preserve invalid rows in immutable snapshots with sensitive fields removed or pseudonymized while quarantining those rows from trusted derivations.

#### Scenario: Audit captures historical data
- **WHEN** the collector reads the runtime JSONL ledger
- **THEN** the source file bytes and metadata remain unchanged
- **AND** the snapshot manifest records the source hash, byte count, and observation time

### Requirement: Safe Source-Fix Decision Gate
A product source fix SHALL be implemented only when a redacted fixture reproduces the defect, the first divergent producer or formula is isolated, and invariant, regression, endpoint, and compatibility tests fail before and pass after the change.

#### Scenario: Root cause is isolated
- **WHEN** one producer emits saved tokens inconsistent with original and optimized tokens
- **THEN** a minimal fix may correct that producer or formula in the isolated worktree
- **AND** historical runtime logs remain untouched

#### Scenario: Root cause remains ambiguous
- **WHEN** multiple sources or version differences can explain the divergence
- **THEN** no product source fix is applied
- **AND** a handoff names the first known divergence, failing fixture, affected revisions, candidate files, and next proof required

### Requirement: Fail-Closed Headline Publication
Dashboard and report headline compression claims SHALL use only reconciled measured or derived values and SHALL display an explicit data-quality warning when coverage or invariants fail.

#### Scenario: Headline source is invalid
- **WHEN** average or best compression exceeds mathematically possible bounds
- **THEN** the headline value is withheld
- **AND** the surface displays the invalid-row count and audit status instead of a savings claim
