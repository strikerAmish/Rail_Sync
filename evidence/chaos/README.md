# Chaos Failure & Recovery Capture Guide

Use this guide to capture a **real, timestamped `recovery_log.txt`** verifying the `POST /api/v1/chaos/trigger` → circuit breaker recovery flow against a running RailSync backend.

## Status
- **Pending live capture:** No synthetic logs are committed here. Run the steps below against your local Docker or staging environment and commit the generated `recovery_log.txt`.

## Steps to Capture
```bash
HOST="http://localhost:8000"
LOG="evidence/chaos/recovery_log.txt"

echo "=== Baseline Health ===" | tee "$LOG"
date -u | tee -a "$LOG"
curl -sS -w "\nHTTP %{http_code}\n" "$HOST/healthz" | tee -a "$LOG"

echo -e "\n=== Trigger Chaos Fault ===" | tee -a "$LOG"
date -u | tee -a "$LOG"
curl -sS -X POST -w "\nHTTP %{http_code}\n" "$HOST/api/v1/chaos/trigger" | tee -a "$LOG"

echo -e "\n=== Poll Until Healthy (every 5s) ===" | tee -a "$LOG"
for i in $(seq 1 80); do
  CODE=$(curl -s -o /dev/null -w "%{http_code}" "$HOST/healthz")
  echo "$(date -u +%H:%M:%S) attempt=$i status=$CODE" | tee -a "$LOG"
  sleep 5
done
```
