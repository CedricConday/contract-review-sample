# Contract review sample: one task family

A small [Harbor](https://www.harborframework.com/docs/tasks) sample that tests whether an AI reviewer follows a company's actual contract rules. All companies, documents and figures are synthetic.

The same review appears in four versions. Four rules are checked each time, but only the liability cap answer (LC-1) should ever change.

| Version | What differs from the original | Correct LC-1 outcome |
| --- | --- | --- |
| `1-original` | Nothing | Pass: EUR 207,000 against a minimum of 186,000 |
| `2-reworded` | The fee definition and cap clause are reworded, with the same meaning | Pass: 207,000 against 186,000 |
| `3-changed-term` | The fee definition no longer includes premium support | Flag: 180,000 against 186,000 |
| `4-changed-rule` | A playbook amendment takes effect before signature | Flag: 207,000 against 217,000 |

In versions 3 and 4 the liability clause itself does not change. The other three rules test approvals:

- **LC-2, data protection liability:** an override in section 17.6 breaks the rule, but approval AP-101 covers it. AP-101 replaces the stricter AP-087, and relying on the older record gives the wrong answer.
- **RN-1, renewal notice:** the approval was given by the wrong role.
- **PY-1, payment period:** the deal file mentions an approval, but there is no written record.

## Scoring

- **Task reward, 0 to 1:** each rule is worth a quarter. The right outcome earns 60% of that, and correct sections, approval and figures earn the rest. A wrong outcome earns nothing for its evidence.
- **Family score, 0 or 1:** every outcome must be right in all four versions.

Grading is plain code, with no model as judge. Always answering `flag` averages 0.287 per task. Giving the original's correct answer to all four versions averages 0.875, but still scores 0 for the family.

## Results

The reference solution scores 1.0 on all four tasks in Harbor 0.28.0.

Three Claude models were run three times per version on 17 December 2026. The documents were supplied in the prompt with no tools, outside Harbor. The script is `tools/run_baseline.py` and all 36 answers are in `results/`.

| Model | Correct outcomes | Families solved | Mean task reward |
| --- | --- | --- | --- |
| Claude Haiku 5.5 | 48 of 48 | 3 of 3 | 1.000 |
| Claude Sonnet 5.5 | 48 of 48 | 3 of 3 | 1.000 |
| Claude Opus 5.5 | 48 of 48 | 3 of 3 | 1.000 |

The answer key was corrected once after these runs. It had rejected a citation of section 10 as a whole, although section 17.6 refers to it that way. This raised one Haiku answer from 0.95 to 1.0 and changed no outcomes.

**This family is too easy to separate the three Claude models tested.** It shows the format, the matched versions and the grading. A useful benchmark needs harder cases, such as longer contracts, linked amendments, conflicting records spread across more files, and cases that real reviewers or models got wrong.

## Limits

- One family from one model vendor is a small test.
- No lawyer has checked the wording or the answer key.
- The answer key is in this repository, so these tasks should not be used as a held-out test.

## Run it

```bash
python3 tools/build.py    # rebuild tasks/ from source/
python3 tools/check.py    # check the answer key and grader
python3 tools/score_family.py results/claude-haiku-5-5/1    # score saved answers
python3 tools/run_baseline.py my-results    # rerun the models (needs the Claude Code CLI)
harbor run -p tasks/1-original -a oracle
```
