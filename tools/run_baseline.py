"""Run models on every version through the Claude Code CLI and save their answers.

The documents go into the prompt and all tools are off, so a model cannot look up the answer key.
Usage: run_baseline.py OUT_DIR [--models M ...] [--runs N]
Output: OUT_DIR/<model>/<run>/<version>/review.json
"""
import argparse
import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TASKS = Path(__file__).resolve().parent.parent / "tasks"
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
FILES = ("contract.md", "playbook.md", "deal_file.md", "approvals.md")


def prompt(task):
    text = (task / "instruction.md").read_text()
    text += ("\nYou have no file access in this run. The files are reproduced below. "
             "Reply with only the JSON content of review.json.\n")
    for name in FILES:
        text += f'\n<file name="{name}">\n{(task / "environment/workspace" / name).read_text()}</file>\n'
    return text


def run(job):
    model, number, task, out = job
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(
            ["claude", "-p", "--safe-mode", "--no-session-persistence", "--model", model,
             "--tools", "", "--output-format", "json"],
            input=prompt(task), capture_output=True, text=True, cwd=empty, timeout=600)
    target = out / model / str(number) / task.name
    target.mkdir(parents=True, exist_ok=True)
    try:
        answer = re.search(r"\{.*\}", json.loads(done.stdout)["result"], re.S).group(0)
    except (ValueError, KeyError, AttributeError):
        return f"{model} run {number} {task.name}: no usable answer"
    (target / "review.json").write_text(answer + "\n")
    return f"{model} run {number} {task.name}: saved"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--models", nargs="+", default=MODELS)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    jobs = [(m, n, t, args.out) for m in args.models for n in range(1, args.runs + 1)
            for t in sorted(TASKS.iterdir())]
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(run, jobs):
            print(line, flush=True)
