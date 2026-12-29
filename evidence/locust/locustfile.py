"""
Locust load test for RailSync FastAPI backend.

Targets real verified endpoints from backend/main.py:
- GET /healthz
- GET /api/v1/audit/ledger

Example headless run (500 VUs, 50/sec spawn rate, 2m duration):
    locust -f evidence/locust/locustfile.py \
      --host http://localhost:8000 \
      --headless -u 500 -r 50 -t 2m \
      --csv=evidence/locust/results \
      --html=evidence/locust/report.html
"""

from locust import HttpUser, between, task


class RailSyncUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(3)
    def health_check(self):
        with self.client.get("/healthz", name="GET /healthz", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Unexpected status {resp.status_code}")

    @task(1)
    def read_audit_ledger(self):
        with self.client.get(
            "/api/v1/audit/ledger", name="GET /api/v1/audit/ledger", catch_response=True
        ) as resp:
            if resp.status_code not in (200, 401, 403):
                resp.failure(f"Unexpected status {resp.status_code}")
