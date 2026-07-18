## ADDED Requirements

### Requirement: Atomic Content-Addressed Snapshots
Each audit or benchmark capture SHALL validate in a temporary location and SHALL become visible only through an atomic rename to a content-addressed directory after successful flush and hash generation.

#### Scenario: Snapshot completes
- **WHEN** all files pass schema and hash validation
- **THEN** the final directory name includes the snapshot content hash
- **AND** no partial file is visible under that final name

#### Scenario: Capture is interrupted
- **WHEN** the writer exits before atomic publication
- **THEN** the temporary capture is excluded from aggregation
- **AND** a later recovery cannot mistake it for a complete snapshot

### Requirement: Immutable Correction Semantics
Published snapshot files SHALL never be overwritten or edited; a correction SHALL create a new snapshot that references the superseded manifest hash and reason.

#### Scenario: Derivation defect is corrected
- **WHEN** a report formula changes after a daily snapshot is published
- **THEN** the original snapshot remains byte-identical
- **AND** the replacement manifest links to the superseded hash

### Requirement: Hash-Chained Manifests
Every snapshot manifest SHALL contain schema version, manifest ID, UTC capture interval, source revision, frozen benchmark manifest hash, relative file paths, byte counts, SHA-256 hashes, redaction version, and previous-manifest hash.

#### Scenario: Manifest chain is verified
- **WHEN** the verifier reads daily manifests in sequence
- **THEN** every file hash and previous-manifest link matches
- **AND** any missing, replaced, or reordered snapshot causes validation failure

### Requirement: Privacy-Preserving Evidence
Raw sensitive evidence SHALL remain local under restrictive permissions, while committed artifacts SHALL contain only allowlisted aggregates, HMAC-pseudonymized identifiers, redacted fixtures, schemas, manifests, and reports.

#### Scenario: Secret or prompt field reaches publication staging
- **WHEN** the allowlist or secret scanner detects a forbidden field or credential pattern
- **THEN** publication fails closed
- **AND** the terminal evidence records only the field category and file path, not the secret value

#### Scenario: Request identifiers are correlated across days
- **WHEN** stable correlation is required
- **THEN** the system uses a locally keyed pseudonym
- **AND** neither the key nor raw identifier is committed

### Requirement: Reproducible Derivations
Every aggregate and report SHALL be reproducible from immutable validated snapshots using a versioned command, code revision, schema version, and frozen configuration.

#### Scenario: Daily report is rebuilt
- **WHEN** the recorded derivation command runs against the same manifests
- **THEN** it produces byte-identical normalized data and matching report-data hash
- **AND** nondeterministic presentation metadata is kept outside the normalized payload

### Requirement: Verified Launch Report
Before multi-day measurement begins, the system SHALL publish a launch report containing audit status, selected alternatives and evidence, manifest hash, environment, exact commands, dry-run results, timer/watchdog status, exact UTC start/stop timestamps, stop conditions, security checks, and untested items.

#### Scenario: Launch report is accepted
- **WHEN** all launch gates pass
- **THEN** the committed report bytes pass secret scan and local hash readback
- **AND** the report identifies the first scheduled measured cell and exact stop time

### Requirement: Daily Immutable Result Reports
The system SHALL create one redacted daily result report and machine-readable aggregate per UTC day, each bound to the day's raw manifest chain and coverage counts.

#### Scenario: Daily boundary passes
- **WHEN** the UTC daily snapshot timer fires
- **THEN** it closes the day's manifest, validates all cell IDs, and writes the redacted report
- **AND** later cells cannot mutate the closed day

### Requirement: Final Report and Remote Readback
The final report SHALL bind all claims and winner decisions to manifest hashes, and committed artifacts SHALL be considered published only after commit, push, immutable remote byte/hash readback, and screenshot QA of the rendered report.

#### Scenario: Remote bytes differ
- **WHEN** the remote blob bytes or SHA-256 do not match the committed local artifact
- **THEN** publication status remains unverified
- **AND** no pointer is handed off as complete
