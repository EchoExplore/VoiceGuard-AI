# VoiceGuard AI

A rule-based safety validation framework for auditing autonomous voice-agent transcripts.

## Features

- Detects privacy disclosures, misleading financial claims, and human-escalation refusals
- Returns rule, severity, and evidence for each violation
- Stores audit history and summary metrics in SQLite
- Provides REST endpoints and an interactive Streamlit dashboard
- Includes engine, API, validation, and batch-audit tests

## One-command setup

```powershell
pip install -r requirements.txt && python -m uvicorn voiceguard.api:app --host 127.0.0.1 --port 8000
```

## Run tests

```powershell
python -m pytest -v
```

## Benchmark

```powershell
python benchmark.py
```

Local benchmark: 100,000 safe transcripts audited in 0.225 seconds, approximately 444,901 audits/second.

## Dashboard

In a second terminal:

```powershell
python -m streamlit run dashboard.py
```

## Docker

```powershell
docker build -t voiceguard-ai .
docker run --rm -p 8000:8000 voiceguard-ai
```

## API

- `GET /` — service health
- `POST /audit` — audit one transcript
- `POST /audit/batch` — audit up to 1,000 transcripts
- `GET /summary` — audit totals and violation statistics

Interactive documentation is available at `http://127.0.0.1:8000/docs`.
