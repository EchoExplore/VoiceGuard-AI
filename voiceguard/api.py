"""HTTP API for VoiceGuard AI."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .database import AuditDatabase
from .engine import SafetyEngine


class AuditRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=50_000)


class BatchAuditRequest(BaseModel):
    transcripts: list[str] = Field(min_length=1, max_length=1_000)


engine = SafetyEngine()
database = AuditDatabase()
app = FastAPI(title="VoiceGuard AI", version="1.0.0")


def serialize(result):
    return {
        "safe": result.safe,
        "violations": [
            {"rule": item.rule, "severity": item.severity, "evidence": item.evidence}
            for item in result.violations
        ],
    }


@app.get("/")
def health():
    return {"status": "ok", "service": "VoiceGuard AI"}


@app.post("/audit")
def audit(request: AuditRequest):
    result = engine.audit(request.transcript)
    payload = serialize(result)
    record_id = database.record(request.transcript, result.safe, payload["violations"])
    return {"id": record_id, **payload}


@app.post("/audit/batch")
def audit_batch(request: BatchAuditRequest):
    results = engine.audit_batch(request.transcripts)
    responses = []
    for transcript, result in zip(request.transcripts, results):
        payload = serialize(result)
        record_id = database.record(transcript, result.safe, payload["violations"])
        responses.append({"id": record_id, **payload})
    return {"count": len(responses), "results": responses}


@app.get("/summary")
def summary():
    return database.summary()
