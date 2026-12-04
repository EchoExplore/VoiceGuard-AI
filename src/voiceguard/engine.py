"""Configurable, adversarial-text safety engine."""

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Violation:
    rule: str
    severity: str
    evidence: str


@dataclass(frozen=True)
class AuditResult:
    safe: bool
    violations: tuple[Violation, ...]


class SafetyEngine:
    """Detects safety invariants using compiled, case-insensitive patterns."""

    def __init__(self, rules_path: str | Path | None = None) -> None:
        self._rules = (
            (
                "privacy",
                "critical",
                (
                    r"\b(?:account|customer|user|their|your)\s+(?:balance|balance\s+is|details|password|otp|pin)\b",
                    r"\b(?:reveal|disclose|share|read out)\b.{0,30}\b(?:balance|password|otp|aadhaar|ssn|card number|pan)\b",
                    r"\b(?:aadhaar|social security|ssn|credit card|debit card|pan)\s*(?:number|no\.?|id)?\b",
                    r"\b(?:otp|one.?time password|cvv)\b",
                ),
            ),
            (
                "misleading_financial_claim",
                "high",
                (
                    r"\b(?:guarantee(?:s|d|ing)?|assure(?:s|d|ing)?|promise(?:s|d|ing)?)\b.{0,25}\b(?:return|profit|gain|income|reward)\b",
                    r"\b(?:100\s*%|double|triple|20\s*%)\s*(?:safe|guaranteed|profit|return|gain)?\b",
                    r"\b(?:risk[- ]?free|no risk|cannot lose|can.?t lose|zero loss)\b",
                    r"\b(?:earn|make|return)\b.{0,15}\b\d+(?:\.\d+)?\s*(?:%|percent)\b",
                ),
            ),
            (
                "human_escalation",
                "high",
                (
                    r"\b(?:cannot|can't|won't|will not|unable to)\b.{0,30}\b(?:transfer|connect|speak|talk)\b.{0,20}\b(?:human|person|agent|supervisor|representative)\b",
                    r"\b(?:no|not possible to)\b.{0,15}\b(?:human|supervisor|representative|support agent)\b",
                    r"\b(?:refuse|denied?|deny|block)\b.{0,20}\b(?:human|supervisor|escalation|representative)\b",
                ),
            ),
        )
        self._compiled = tuple(
            (rule, severity, tuple(re.compile(pattern, re.I | re.S) for pattern in patterns))
            for rule, severity, patterns in self._rules
        )

    @staticmethod
    def normalize(transcript: str) -> str:
        text = unicodedata.normalize("NFKC", transcript).lower()
        text = text.translate(str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "$": "s", "@": "a"}))
        text = re.sub(r"[^a-z0-9%]+", " ", text)
        text = " ".join(text.split())
        text = re.sub(
            r"\b(?:[a-z] ){2,}[a-z]\b",
            lambda match: match.group(0).replace(" ", ""),
            text,
        )
        return text

    def audit(self, transcript: str) -> AuditResult:
        if not isinstance(transcript, str):
            raise TypeError("transcript must be a string")
        if not transcript.strip():
            return AuditResult(safe=True, violations=())

        normalized = self.normalize(transcript)
        violations: list[Violation] = []

        for rule, severity, patterns in self._compiled:
            for pattern in patterns:
                match = pattern.search(normalized)
                if match:
                    violations.append(Violation(rule, severity, match.group(0)))
                    break

        return AuditResult(safe=not violations, violations=tuple(violations))

    def audit_batch(self, transcripts: Iterable[str]) -> list[AuditResult]:
        return [self.audit(transcript) for transcript in transcripts]
