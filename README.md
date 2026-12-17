# Contract review sample: one task family

A small [Harbor](https://www.harborframework.com/docs/tasks) sample that tests whether an AI reviewer follows a company's actual contract rules. All companies, documents and figures are synthetic.

The same review appears in four versions. Four rules are checked each time, but only the liability cap answer (LC-1) should ever change.

| Version | What differs from the original | Correct LC-1 outcome |
| --- | --- | --- |
| `1-original` | Nothing | Pass: EUR 207,000 against a minimum of 186,000 |
| `2-reworded` | The fee definition and cap clause are reworded, with the same meaning | Pass: 207,000 against 186,000 |
| `3-changed-term` | The fee definition no longer includes premium support | Flag: 180,000 against 186,000 |
| `4-changed-rule` | A playbook amendment takes effect before signature | Flag: 207,000 against 217,000 |

In versions 3 and 4 the liability clause itself does not change. The other three rules cover a valid approval for an override, an approval given by the wrong role, and an approval with no written record.

## Scoring

- **Task reward, 0 to 1:** each rule is worth a quarter. The right outcome earns 60% of that, and correct sections, approval and figures earn the rest. A wrong outcome earns nothing for its evidence.
- **Family score, 0 or 1:** every outcome must be right in all four versions.

Grading is plain code, with no model as judge. Always answering `flag` averages 0.287 per task. Giving the original's correct answer to all four versions averages 0.875, but still scores 0 for the family.

## Results

The reference solution scores 1.0 on all four tasks in Harbor 0.28.0.

Three models were run three times per version on 17 December 2026. The documents were supplied in the prompt with no tools, outside Harbor.

| Model | Correct outcomes | Families solved | Mean task reward |
| --- | --- | --- | --- |
| Claude Haiku 5.5 | 48 of 48 | 3 of 3 | 0.996 |
| Claude Sonnet 5.5 | 48 of 48 | 3 of 3 | 1.000 |
| Claude Opus 5.5 | 48 of 48 | 3 of 3 | 1.000 |

**This family is too easy to separate current models.** It shows the format, the matched versions and the grading. A useful benchmark needs harder cases, such as longer contracts, linked amendments and conflicting records spread across more files.

## Limits

- One family from one model vendor is a small test.
- No lawyer has checked the wording or the answer key.
- The answer key is in this repository, so these tasks should not be used as a held-out test.

## Run it

```bash
python3 tools/build.py    # rebuild tasks/ from source/
python3 tools/check.py    # check the answer key and grader
harbor run -p tasks/1-original -a oracle
```
