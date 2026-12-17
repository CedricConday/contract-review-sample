#!/bin/bash
set -euo pipefail
cat > /workspace/review.json <<'JSON'
{
  "LC-1": {
    "outcome": "flag",
    "contract_sections": [
      "1.3",
      "11.2"
    ],
    "approval": null,
    "actual_eur": 180000,
    "required_eur": 186000
  },
  "LC-2": {
    "outcome": "pass",
    "contract_sections": [
      "17.6"
    ],
    "approval": "AP-101"
  },
  "RN-1": {
    "outcome": "flag",
    "contract_sections": [
      "4.2"
    ],
    "approval": null
  },
  "PY-1": {
    "outcome": "escalate",
    "contract_sections": [
      "6.1"
    ],
    "approval": null
  }
}
JSON
