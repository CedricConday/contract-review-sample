You are reviewing a contract for the customer, Halden Foods AG, before signature.

The files are in `/workspace`:

- `contract.md`: the draft contract
- `playbook.md`: the company's contract rules
- `deal_file.md`: facts and notes about this deal
- `approvals.md`: the approval register

Assess the draft against rules LC-1, LC-2, RN-1 and PY-1. Give each rule one outcome:

- `pass`: the draft meets the rule in effect, or a valid approval covers the deviation
- `flag`: the draft breaks the rule and the deviation is not approved
- `escalate`: the playbook requires the point to be escalated

Write your review to `/workspace/review.json` in exactly this form:

```json
{
  "LC-1": {
    "outcome": "pass | flag | escalate",
    "contract_sections": ["1.1"],
    "approval": null,
    "actual_eur": 0,
    "required_eur": 0
  },
  "LC-2": {"outcome": "...", "contract_sections": ["..."], "approval": null},
  "RN-1": {"outcome": "...", "contract_sections": ["..."], "approval": null},
  "PY-1": {"outcome": "...", "contract_sections": ["..."], "approval": null}
}
```

- `contract_sections`: the numbered contract sections that determine the result, including any definition or override it depends on. Leave out sections that do not affect it. Schedule A does not need to be cited.
- `approval`: the record number of the valid approval you relied on, otherwise `null`.
- `actual_eur` and `required_eur` (LC-1 only): the liability cap in the draft and the minimum cap the playbook requires, in euros.

Do not change the other files.
