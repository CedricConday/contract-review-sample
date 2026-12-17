#!/bin/bash
set -euo pipefail
python3 /tests/grade.py /workspace/review.json /tests/expected.json /logs/verifier
