# VoiceGuard AI — Technical Submission

## Problem and Scope

VoiceGuard AI continuously audits voice-agent transcripts for privacy disclosures, misleading financial promises, and refusal of human escalation. It accepts transcript text, applies deterministic safety rules, records the result, and exposes aggregate metrics. Raw audio is outside the current scope because converting transcripts to a separate speech-processing stage would not improve the safety invariants themselves.

## Architecture

The system has four small layers. The `SafetyEngine` normalizes and checks text against versioned rule phrases. The FastAPI service validates request boundaries and exposes single and batch endpoints. SQLite provides durable append-only audit records and avoids an external database requirement. Streamlit reads summary statistics for operations review.

The API separates detection from persistence, so the engine can be reused by the API, batch jobs, or future streaming consumers. SQLite transactions persist one audit record per submitted call. Batch processing preserves input order and has a bounded request size.

## Safety Design

Rules are explicit and auditable rather than probabilistic. This makes every allowed and blocked case reproducible, which is suitable for regression testing and invariant verification. Each violation contains a stable rule identifier, severity, and matched evidence phrase. A transcript is safe only when no violation is found. Unknown or non-string input is rejected, preventing silent interpretation of invalid data.

The initial severity model is CRITICAL for privacy, HIGH for financial and escalation failures, and medium or low for future rule categories. The engine deliberately reports all distinct rule failures instead of stopping at the first match.

## Scale and Performance

The target is 100,000 daily calls, or roughly 1.16 calls per second as a daily average. A local benchmark audited 100,000 safe transcripts in 0.225 seconds, about 444,901 audits per second. This demonstrates substantial headroom for the stated average load, although it excludes network, queueing, and SQLite persistence overhead. Production throughput should be measured with API and database benchmarks before deployment.

For larger deployments, the stateless API instances can scale horizontally behind a load balancer, and writes can move to a managed queue or database. SQLite is appropriate for a local prototype but may become a write bottleneck.

## Validation

Automated tests cover safe input, all core violation categories, multiple violations, invalid types, batch ordering, API health, request validation, persistence summaries, and batch endpoints. The current suite passes 12 tests.

## Limitations

Phrase matching can miss paraphrased or multilingual violations and can be influenced by negation. Production use should add a transparent ML or semantic classifier alongside deterministic invariants, with human review. It should also add authentication, encryption, data-retention controls, and redaction before storing transcripts.
