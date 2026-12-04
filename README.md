# VoiceGuard AI

## Problem

AI Voice Agent Safety & Invariant Verification — continuously audits autonomous voice-agent transcripts for privacy disclosure, misleading financial claims, and refusal of human escalation.

## Run end to end

```powershell
docker compose up --build
```

Open `http://127.0.0.1:8000/docs` (API) and `http://127.0.0.1:8000/` (health). The dashboard runs separately with `python -m streamlit run dashboard.py`.

Local setup:

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
python -m uvicorn src.voiceguard.api:app --host 127.0.0.1 --port 8000
```

## Architecture

Transcript → normalization → compiled safety patterns → violation severity mapping → SQLite audit record → summary API/dashboard.

## Tests

```powershell
python -m pytest -v
python benchmark.py
```

The suite covers safe conversations, privacy, financial claims, escalation refusals, invalid input, batch ordering, API validation, and persistence summaries.

## Submission files

- `SUBMISSION.md`: required 800-word technical report
- `AI_ASSISTANCE_AUDIT.md`: mandatory AI assistance log
- `Dockerfile` and `docker-compose.yml`: reproducible execution
- `src/`: modular application code
- `tests/`: automated unit and API tests

## API

- `GET /` — health
- `POST /audit` — audit one transcript
- `POST /audit/batch` — audit a bounded batch
- `GET /summary` — total and severity statistics

## Benchmarks

Environment: Windows laptop, Python 3.11.15. Current local result: 100,000 transcripts in 5.087 seconds, approximately 19,658 engine audits/second. This engine-only result excludes network and database overhead; it is not presented as API latency or a production SLA.
