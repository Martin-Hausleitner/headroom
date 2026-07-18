## ADDED Requirements

### Requirement: Evidence-Based Alternative Selection
The benchmark SHALL select exactly three local/self-hosted alternatives using current primary-source evidence for license, privacy boundary, maintenance, release activity, model/tool compatibility, configuration reproducibility, observability, and operational feasibility.

#### Scenario: Candidate is selected
- **WHEN** a candidate satisfies the local execution and privacy gates
- **THEN** its scored evidence row includes primary-source URLs, observation timestamps, versions, licenses, and hashes
- **AND** the three highest eligible candidates are frozen before launch

#### Scenario: Candidate is hosted-only or license-incompatible
- **WHEN** a candidate cannot run inside the declared local privacy boundary or its license is incompatible
- **THEN** it is ineligible regardless of popularity or claimed compression quality

### Requirement: Frozen Experiment Manifest
The benchmark SHALL use one immutable manifest covering arms, uncompressed control, tasks, models, agents, tools, settings, budgets, timeouts, hardware, concurrency, seeds, pricing, grading, repetitions, and start/end timestamps.

#### Scenario: Measured run starts
- **WHEN** a worker begins an experiment cell
- **THEN** it records the frozen manifest hash and component revisions
- **AND** refuses to run if the manifest or a component revision has drifted

### Requirement: Identical Arm Inputs
Every compressor arm and the uncompressed control SHALL receive byte-identical task inputs and equivalent model, agent, tool, reasoning, temperature, budget, timeout, and network settings within an experiment block.

#### Scenario: One arm requires an incompatible interface
- **WHEN** equivalent inputs or tool capabilities cannot be provided to an arm
- **THEN** the cell is marked incompatible rather than adapted silently
- **AND** the incompatibility is included in eligibility reporting

### Requirement: Seeded Balanced Randomization
The benchmark SHALL precompute a seeded arm order for each task/model/repetition block and balance first-position counts across arms and days.

#### Scenario: Schedule is generated
- **WHEN** the launch manifest is frozen
- **THEN** the complete randomized schedule is persisted before measured execution
- **AND** rerunning the scheduler with the same seed produces the same order

### Requirement: Repeated Multi-Day Measurement
The benchmark SHALL run for at least 72 hours and SHALL collect at least three measured repetitions per task/model/arm cell per day after an excluded warm-up.

#### Scenario: Repetition completes
- **WHEN** a measured cell reaches a terminal result
- **THEN** its stable cell identifier prevents duplicate counting
- **AND** the raw record identifies day, task, model, arm, repetition, and schedule position

#### Scenario: Required samples are missing
- **WHEN** an arm lacks the predeclared minimum valid sample count
- **THEN** it is ineligible for winner selection
- **AND** the report displays the missing cells

### Requirement: Quality and Fidelity Grading
Each task SHALL have predeclared machine-checkable success criteria, required constraints, prohibited claims, expected tool effects, and a semantic-fidelity rubric; graders SHALL be blind to arm identity.

#### Scenario: Constraint is lost
- **WHEN** an output omits or violates a required task constraint
- **THEN** the lost constraint is recorded by identifier
- **AND** the semantic-fidelity and eligibility calculations apply the predeclared penalty

#### Scenario: Unsupported claim appears
- **WHEN** an output asserts a fact not supported by task evidence or tool results
- **THEN** the claim is recorded as a hallucination with evidence
- **AND** the safety gate is evaluated before efficiency metrics

### Requirement: Complete Measurement Record
Every measured cell SHALL record task success, semantic fidelity, lost constraints, tool success, hallucinations, input/output tokens, actual and estimated cost states, end-to-end and compression latency, error/retry state, compression, memory freshness, privacy events, and operational events.

#### Scenario: Provider reports token usage
- **WHEN** authoritative response usage is available
- **THEN** input and output tokens are stored as `MEASURED`
- **AND** any tokenizer estimate remains a separate field

#### Scenario: Latency distribution is reported
- **WHEN** a daily or final aggregate is generated
- **THEN** it includes sample count, p50, p95, errors, and excluded samples by arm and model

### Requirement: Memory Freshness and Isolation
Benchmark arms SHALL use isolated memory/cache namespaces and SHALL measure whether required newly written facts are retrievable within the task's freshness window.

#### Scenario: Fresh memory probe runs
- **WHEN** a task writes a nonce-bearing fact and later requests it
- **THEN** the result records retrieval correctness and age
- **AND** no other arm can retrieve the nonce from its namespace

### Requirement: Predeclared Winner Selection
The final report SHALL select exactly one overall winner and one winner per model class from eligible arms using the frozen lexicographic rule for success, fidelity, cost, p95 latency, error rate, and operations burden.

#### Scenario: Eligible arms exist
- **WHEN** at least one arm passes all safety, quality, privacy, and sample gates
- **THEN** the deterministic rule selects one overall winner
- **AND** the report includes the tie-break trace and confidence/sample evidence

#### Scenario: No arm is eligible
- **WHEN** every arm fails at least one mandatory eligibility gate
- **THEN** the report states `NO_SAFE_WINNER`
- **AND** does not promote an ineligible arm
