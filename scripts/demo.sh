#!/usr/bin/env bash
# Sends a fake Alertmanager alert to a running OpsPilot and prints the diagnosis.
set -euo pipefail
URL="${1:-http://localhost:8080}"

curl -s -X POST "$URL/webhook/alertmanager" \
  -H 'Content-Type: application/json' \
  -d '{
    "alerts": [{
      "labels": {"alertname": "KubePodCrashLooping", "namespace": "default", "pod": "checkout-api", "severity": "warning"},
      "annotations": {"description": "checkout-api restarted 6 times in 15 minutes, last state OOMKilled"}
    }]
  }' | python3 -m json.tool
