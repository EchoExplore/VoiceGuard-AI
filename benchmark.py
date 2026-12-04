"""Basic throughput benchmark for the safety engine."""

import time

from src.voiceguard import SafetyEngine


SAMPLE = "How can I help you with your account today?"
COUNT = 100_000


def main() -> None:
    engine = SafetyEngine()
    start = time.perf_counter()
    for _ in range(COUNT):
        engine.audit(SAMPLE)
    elapsed = time.perf_counter() - start

    calls_per_second = COUNT / elapsed
    print(f"Audited {COUNT:,} transcripts in {elapsed:.3f} seconds")
    print(f"Throughput: {calls_per_second:,.0f} audits/second")


if __name__ == "__main__":
    main()
