# Locust Load-Test Environment & Reproduction Guide

This directory holds the reproducible Locust harness targeting the verified FastAPI endpoints in `backend/main.py`.

## Status
- **Included:** `locustfile.py` (runnable load-test script).
- **Pending fresh run artifact:** Exported `results_stats.csv` and `report.html` have **not** been fabricated here. Run the command below against your target environment and commit the generated CSV/HTML files.

## How to Reproduce
```bash
pip install locust

# Local Docker Compose backend
locust -f evidence/locust/locustfile.py \
  --host http://localhost:8000 \
  --headless -u 500 -r 50 -t 2m \
  --csv=evidence/locust/results \
  --html=evidence/locust/report.html
```

## Environment Checklist (fill in after running)
| Parameter | Value |
| :--- | :--- |
| Target URL | `http://<host>` |
| Compute tier / Instance | *(e.g., AWS EB `t3.micro` / local Docker)* |
| Database / Cache | *(e.g., PostgreSQL 15, Redis 7)* |
| Region | *(e.g., `ap-northeast-1`)* |
| Virtual Users (`-u`) / Spawn rate (`-r`) | `500` / `50s⁻¹` |
| Duration (`-t`) | `2m` |
| Observed RPS / P95 / Failure % | *(attach from `results_stats.csv`)* |
