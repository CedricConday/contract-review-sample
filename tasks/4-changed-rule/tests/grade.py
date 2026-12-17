"""Deterministic grader. Writes a reward from 0 to 1 plus a breakdown."""
import json
import sys
from pathlib import Path

RULES = ("LC-1", "LC-2", "RN-1", "PY-1")


def grade(review, expected):
    details, total = {}, 0.0
    for rule in RULES:
        want = expected[rule]
        got = review.get(rule) if isinstance(review, dict) else None
        got = got if isinstance(got, dict) else {}
        outcome = got.get("outcome") == want["outcome"]
        raw = got.get("contract_sections")
        cited = {s.strip() for s in raw if isinstance(s, str)} if isinstance(raw, list) else set()
        required = set(want["sections"])
        allowed = required | set(want["also_accepted"])
        checks = {
            "sections": required <= cited <= allowed,
            "approval": "approval" in got and got["approval"] == want["approval"],
        }
        for key in ("actual_eur", "required_eur"):
            if key in want:
                value = got.get(key)
                checks[key] = type(value) in (int, float) and value == want[key]
        # Supporting evidence earns nothing when the outcome is wrong.
        evidence = sum(checks.values()) / len(checks)
        score = (0.6 + 0.4 * evidence) if outcome else 0.0
        details[rule] = {"outcome": outcome, **checks, "score": round(score, 4)}
        total += score / len(RULES)
    return round(total, 4), details


def main(review_path, expected_path, out_dir):
    expected = json.loads(Path(expected_path).read_text())
    try:
        review = json.loads(Path(review_path).read_text())
        error = None
    except (OSError, ValueError) as exc:
        review, error = {}, f"{type(exc).__name__}: {exc}"
    reward, details = grade(review, expected)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "details.json").write_text(
        json.dumps({"reward": reward, "error": error, "rules": details}, indent=2) + "\n")
    (out / "reward.txt").write_text(f"{reward}\n")
    print(json.dumps({"reward": reward, "error": error, "rules": details}, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:4])
