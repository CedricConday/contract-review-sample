"""Score a family: 1 only if every outcome is right in all four versions.

Usage: score_family.py DIR   (DIR/<version>/review.json for each version)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "source"))
from grade import grade  # noqa: E402

correct = True
for task in sorted((ROOT / "tasks").iterdir()):
    expected = json.loads((task / "tests/expected.json").read_text())
    try:
        review = json.loads((Path(sys.argv[1]) / task.name / "review.json").read_text())
    except (OSError, ValueError):
        review = {}
    reward, details = grade(review, expected)
    misses = [f"{r}.{c}" for r, d in details.items() for c, ok in d.items() if c != "score" and not ok]
    correct &= all(d["outcome"] for d in details.values())
    print(f"{task.name}: {reward} {'missed ' + ', '.join(misses) if misses else ''}".rstrip())
print(f"family: {int(correct)}")
