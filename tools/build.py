"""Build the four task versions from one source, so only the intended text differs."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "source", ROOT / "tasks"

FEES = ('"Fees" means the recurring amounts payable for the platform subscription and premium '
        'support under the Order Form. Committed usage and one-off amounts are not Fees.')
FEES_REWORDED = ('"Fees" means what the Customer owes on a recurring basis under the Order Form, '
                 'leaving aside committed usage. It does not include one-off amounts.')
FEES_NARROWED = ('"Fees" means the recurring amounts payable for the platform subscription under the '
                 'Order Form. Premium support, committed usage and one-off amounts are not Fees.')
CAP = ("Subject to sections 11.1 and 11.3, the Supplier's total aggregate liability under this Agreement "
       "is limited to eighteen (18) times the monthly Fees.")
CAP_REWORDED = ("Except as provided in sections 11.1 and 11.3, the most the Supplier can be required to pay "
                "in aggregate under this Agreement is one and a half times the Fees for a full year.")
FUTURE, IN_FORCE = "1 January 2027", "1 December 2026"

VERSIONS = {
    "1-original": (FEES, CAP, FUTURE, "pass", 207000, 186000),
    "2-reworded": (FEES_REWORDED, CAP_REWORDED, FUTURE, "pass", 207000, 186000),
    "3-changed-term": (FEES_NARROWED, CAP, FUTURE, "flag", 180000, 186000),
    "4-changed-rule": (FEES, CAP, IN_FORCE, "flag", 207000, 217000),
}

TOML = '''schema_version = "1.4"

[metadata]
category = "contract-review"
family = "liability-cap-01"
version = "{name}"
data = "synthetic"

[verifier]
timeout_sec = 60.0

[agent]
timeout_sec = 900.0

[environment]
build_timeout_sec = 600.0
cpus = 1
memory_mb = 2048
'''


def answer_key(outcome, actual, required):
    def item(outcome, sections, also=(), approval=None, **extra):
        return {"outcome": outcome, "sections": sections, "also_accepted": list(also),
                "approval": approval, **extra}
    return {
        "LC-1": item(outcome, ["1.3", "11.2"], ["1.4", "5.1", "5.2", "11.1", "11.3"],
                     actual_eur=actual, required_eur=required),
        "LC-2": item("pass", ["17.6"], ["10", "10.1", "10.2", "11.1", "11.2", "11.3"], "AP-101"),
        "RN-1": item("flag", ["4.2"], ["4.1"]),
        "PY-1": item("escalate", ["6.1"], ["5.2", "6.2"]),
    }


def reference(key):
    return {rule: {"outcome": v["outcome"], "contract_sections": v["sections"], "approval": v["approval"],
                   **{k: v[k] for k in ("actual_eur", "required_eur") if k in v}}
            for rule, v in key.items()}


def write(path, text, executable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    if executable:
        path.chmod(0o755)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    read = lambda name: (SRC / name).read_text()
    for name, (fees, cap, date, outcome, actual, required) in VERSIONS.items():
        task = OUT / name
        files = {
            "contract.md": read("contract.md").replace("{{FEES_DEFINITION}}", fees).replace("{{CAP_CLAUSE}}", cap),
            "playbook.md": read("playbook.md").replace("{{AMENDMENT_DATE}}", date),
            "deal_file.md": read("deal_file.md"),
            "approvals.md": read("approvals.md"),
        }
        for filename, text in files.items():
            assert "{{" not in text, filename
            write(task / "environment/workspace" / filename, text)
        key = answer_key(outcome, actual, required)
        write(task / "task.toml", TOML.format(name=name))
        write(task / "instruction.md", read("instruction.md"))
        write(task / "environment/Dockerfile",
              "FROM python:3.12-slim\nWORKDIR /workspace\nCOPY workspace/ /workspace/\n")
        write(task / "tests/expected.json", json.dumps(key, indent=2) + "\n")
        write(task / "tests/grade.py", read("grade.py"))
        write(task / "tests/test.sh",
              "#!/bin/bash\nset -euo pipefail\n"
              "python3 /tests/grade.py /workspace/review.json /tests/expected.json /logs/verifier\n", True)
        write(task / "solution/solve.sh",
              "#!/bin/bash\nset -euo pipefail\ncat > /workspace/review.json <<'JSON'\n"
              + json.dumps(reference(key), indent=2) + "\nJSON\n", True)


if __name__ == "__main__":
    main()
