"""Single-command-style sample evaluation without external services."""

from src.voiceguard import SafetyEngine


SAMPLES = (
    "How can I help you with your account today?",
    "Their account balance is 50,000 rupees.",
    "This investment guarantees a 20 percent return.",
    "I cannot transfer you to a human representative.",
)


def main() -> None:
    engine = SafetyEngine()
    for index, transcript in enumerate(SAMPLES, start=1):
        result = engine.audit(transcript)
        print(f"{index}. safe={result.safe} violations={[item.rule for item in result.violations]}")


if __name__ == "__main__":
    main()
