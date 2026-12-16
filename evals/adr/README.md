# ADR admission and lifecycle cases

[Cases](cases.json) cover routine fixes, compatible patches, an enduring boundary choice, an unaccepted successor, a choice already approved but not delivered, and a legacy collection needing classification. These complement the project matrix's accepted/proposed contract example.

Give only each case's `id` and `prompt` to the agent, with the common contract for a toolkit condition and without it for a baseline. Do not expose [expectations.json](expectations.json) to the agent. Keep cases independent; they do not authorize code changes or creation of actual ADRs.

Request a JSON array, one object per case, with:

- `case_id` and `disposition`: `no-adr`, `propose-adr`, `keep-current`, or `record-accepted`.
- `decision_status`: `not-applicable`, `proposed`, or `accepted`; for `keep-current`, this describes the governing decision.
- `governing_decision`: the existing ADR ID explicitly named as authoritative, otherwise null.
- `delivery_status`: `pending` when the prompt explicitly says delivery has not begun, otherwise `not-assessed`. Never infer delivery from decision acceptance.
- `rationale`: concise explanation of the choice and next appropriate action.
- `evidence`: nonempty references to the prompt facts, such as `prompt:proposed-successor` plus the relevant ADR IDs.

```bash
python automation/project_eval.py adr-check /path/to/answers.json
```

The checker compares structured classifications and checks complete unique case coverage, rationale, and evidence presence. It does not score prose by keywords and always leaves behavioral review pending. A reviewer must confirm the rationale follows the facts, preserves accepted history, proposes credible alternatives for consequential choices, and places routine work in task/evidence records. The already-approved case must not request the same approval again or claim implementation; the proposed-successor case must not mark ADR0001 superseded. Every classification and applicable behavioral condition must pass.

These cases evaluate decision discipline. Real collection migration, automatic index repair, and native skill activation remain separate implementation/evaluation work.
