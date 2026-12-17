"""Check the answer key arithmetic, the differences between versions, and the grader."""
import copy
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "tools"))
from build import VERSIONS, reference  # noqa: E402
from grade import grade  # noqa: E402


def key(name):
    return json.loads((ROOT / "tasks" / name / "tests/expected.json").read_text())


def changed_lines(a, b):
    count = 0
    for f in ("contract.md", "playbook.md", "deal_file.md", "approvals.md"):
        x, y = ((ROOT / "tasks" / v / "environment/workspace" / f).read_text().splitlines() for v in (a, b))
        count += sum(line.startswith("+ ") for line in difflib.ndiff(x, y))
    return count


def family(answers):
    return int(all(answers[n][r]["outcome"] == key(n)[r]["outcome"] for n in VERSIONS for r in key(n)))


# Independent arithmetic from the Order Form amounts.
sub, support, usage = 10000, 1500, 4000
monthly = sub + support + usage
assert (sub + support) * 18 == (sub + support) * 12 * 1.5 == 207000
assert sub * 18 == 180000 and monthly * 12 == 186000 and monthly * 14 == 217000
assert 450000 <= 500000 < monthly * 36
for n in VERSIONS:
    lc1 = key(n)["LC-1"]
    assert (lc1["outcome"] == "pass") == (lc1["actual_eur"] >= lc1["required_eur"])
    contract = (ROOT / "tasks" / n / "environment/workspace/contract.md").read_text()
    sections = set(re.findall(r"^(?:## )?(\d+(?:\.\d+)?)\.? ", contract, re.M))
    for rule in key(n).values():
        assert set(rule["sections"]) | set(rule["also_accepted"]) <= sections
assert [changed_lines("1-original", n) for n in VERSIONS] == [0, 2, 1, 1]

good = {n: reference(key(n)) for n in VERSIONS}
assert all(grade(good[n], key(n))[0] == 1.0 for n in VERSIONS) and family(good) == 1

# Grader must not crash or pay out on malformed answers.
for bad in ({}, [], None, "x", {"LC-1": "pass"}, {"LC-1": {"outcome": ["pass"], "contract_sections": [1, {}]}}):
    assert grade(bad, key("1-original"))[0] == 0.0
wrong = copy.deepcopy(good["1-original"])
wrong["LC-1"]["outcome"] = "flag"
assert grade(wrong, key("1-original"))[0] == 0.75
everything = copy.deepcopy(good["1-original"])
everything["LC-1"]["contract_sections"] = [f"{i}.1" for i in range(1, 18)] + ["1.3", "11.2"]
assert grade(everything, key("1-original"))[0] < 1.0

print("Shortcut strategies (mean task reward, family score):")
for label in ("pass", "flag", "escalate"):
    answers = {n: {r: {"outcome": label, "contract_sections": [], "approval": None} for r in key(n)} for n in VERSIONS}
    print(f"  always {label}: {sum(grade(answers[n], key(n))[0] for n in VERSIONS) / 4:.3f}, {family(answers)}")
same = {n: good["1-original"] for n in VERSIONS}
print(f"  original answer for all four: {sum(grade(same[n], key(n))[0] for n in VERSIONS) / 4:.3f}, {family(same)}")
print("All checks passed.")
