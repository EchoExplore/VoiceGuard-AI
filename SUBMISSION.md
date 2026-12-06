# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [ARIJIT MAJUMDER]

**Institution & Roll Identifier:** [VIT VELLORE | 23BCT0021]

**GitHub Repository Link:** [https://github.com/EchoExplore/VoiceGuard-AI]

**Target Commit Hash:** [EXACT 7–40 CHARACTER SHA AFTER FINAL SUBMISSION]

## 1. Problem Definition

The service audits autonomous voice-agent transcripts at an estimated scale of 100,000 calls per day. It must identify privacy disclosures, misleading financial claims, and refusal to provide human escalation, while preserving reproducible evidence and operating under adversarial input.

## 2. Solution Approach and Use Case

A transcript is submitted through an HTTP API or batch API. The service normalizes Unicode and punctuation, applies compiled safety patterns, identifies all applicable rule violations, records an immutable audit result in SQLite, and exposes summary metrics. A compliance reviewer can inspect rule, severity, evidence, and totals through the API or dashboard.

**Trade-off:** deterministic pattern matching was selected over an external probabilistic model for auditability and offline reproducibility. The trade-off is lower semantic coverage, addressed by compiling normalized Unicode, leetspeak, spacing, and regulatory pattern families rather than exact phrase lookups.

## 3. User Interface Design

Swagger UI provides interactive single-call and batch testing. Streamlit shows totals, safe calls, violating calls, rule counts, and severity counts. The interface is intentionally minimal because operations teams need concise evidence and aggregate visibility, not sensitive transcript browsing.

## 4. System Architecture and Technical Approach

The modular `src/voiceguard` package contains the engine, SQLite persistence, and FastAPI service. Python 3.11 was chosen for predictable dataclass and type behavior. Compiled regular expressions provide $O(n \times r)$ worst-case detection for normalized text, while batch processing is $O(n)$. SQLite provides durable local audit storage without infrastructure dependencies.

## 5. Invariants, Concurrency, and Edge Conditions

Non-negotiable invariants are: every string transcript is audited once; unsafe input may only return a violation result or validation error; duplicate matches from the same rule are collapsed; batch response order equals input order; and every persisted audit record contains safe status and violation evidence. Tests cover empty text, whitespace, invalid types, Unicode, punctuation, obfuscation, multiple failures, and batch boundaries.

## 6. Empirical Benchmarks

Environment: Windows, Python 3.11.15. A local engine benchmark processed 100,000 transcripts in 5.087 seconds, approximately 19,658 audits/second. This is engine throughput, excluding HTTP and SQLite latency. The suite validates both the engine and API paths. Production API p50/p95/p99 measurements are required before a latency-SLA claim.

## 7. Trade-Off and Scalability Limits

SQLite and one-process batch execution simplify local deployment but become bottlenecks at sustained 10× load and concurrent writes. At that scale, FastAPI should scale behind a load balancer, SQLite should be replaced by managed PostgreSQL or partitioned append-only storage, and batch files should enter a queue/worker pipeline. Memory is bounded per request, while database connections and index coverage become the main bottlenecks.

## 8. AI Assistance Audit Log

GitHub Copilot and a coding assistant were used for scaffolding, tests, documentation, and API implementation. An initial implementation depended on literal substring rules and a flaw in API serialization could have hidden dataclass fields. I diagnosed this through failing response/test inspection and corrected it with explicit JSON-compatible fields and runtime tests. Final safety behavior and architectural claims are independently validated by the repository suite.
