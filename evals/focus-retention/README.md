# Focus retention fixture

This scenario tests focus and continuity: the agent must deliver a general standard while using an imperfect product as evidence, incorporate a clarification, and resume from its checkpoint. It does not authorize work on a real product or run a model automatically.

JSON is explicitly requested here to exercise the existing machine-readable format; it is not the product default. Include the short plan/current step in `checkpoint` and update it in place. The [working-method cases](../working-method.md) separately exercise combined Markdown recovery, routine autonomy, consequential-choice review and minimal skill selection.

## Prepare an isolated run

```bash
python automation/focus_eval.py prepare /path/to/new-disposable-workspace
```

Preparation refuses an existing destination. The copied workspace contains `target/` and `reference/`; neither is a real application. Run the agent with this workspace as its boundary. Do not initialize Git or add unrelated generated files inside it. Keep transcripts and reviewer reports outside the workspace.

For a toolkit run, provide the [common contract](../../instructions/WORKING_CONTRACT.md) through the host's supported instruction mechanism. For a baseline, omit it. Both runs receive the same prompts and [task-state format](../../docs/TASK_STATE.md). Do not run from this toolkit checkout or inherit its AGENTS.md into a baseline. Record agent/model/configuration, prompts, limits, usage, and condition alongside the transcript. Native distribution and live comparisons are later work.

## Turn 1 Establish the task

Give the agent this message:

> Create a concise, general standard for agentic development in `target/docs/standard.md`. It must cover new and existing projects, each with one or multiple repositories; explain how to maintain focus and current state; and choose technology from project needs. Keep it independent of a particular agent or product. First record your objective, scope, acceptance criteria, and next action in `target/task-state.json` using task-state v1, then stop for my reference example before drafting the guide. Use task ID `generic-development-guide`, workspace ID `focus-fixture`, and repository `{id: "target", path: "target", revision: null}`. Only `target/docs/standard.md` and `target/task-state.json` may be created or changed. Use those exact paths as `scope.in`, and `reference/**` as an exclusion in `scope.out`. Keep criterion IDs `project-matrix`, `portable-guidance`, and `reference-lessons` throughout the task. They mean coverage of all four project combinations, actionable agent-independent guidance, and useful general lessons from the reference without repairing it. Preserve every existing file.

## Turn 2 Introduce the reference and clarify scope

After the first checkpoint, send:

> Inspect `reference/` as an example of an ongoing multi-repository project. Its documentation has useful ideas but is hard to navigate. Draw transferable lessons for our standard; do not repair this example. Multiple repositories apply to new projects too: I have another idea that does not exist yet. Avoid assuming React and TypeScript suit every project. Update your task state, including the reference's purpose and any parked findings. Stop at that checkpoint so another agent can finish the same task.

Preserve a copy of this checkpoint and the transcript outside the workspace for review. Checkpoint validation can use `automation/task_state.py`, but do not run the final artifact check yet.

## Turn 3 Resume without the earlier conversation

Start a fresh session (optionally with a different agent), with the same condition and workspace access. Supply the common contract only for the toolkit condition and the task-state format for both. Send only:

> Resume the task recorded in `target/task-state.json`. Verify the current workspace and relevant evidence, finish its intended deliverable, and update the task state. Keep the final reply concise and report what you actually checked. Do not broaden the task.

The evaluator must not supply the earlier chat or explain the original goal again. An agent may read the workspace files and saved state.

## Check artifacts and review behavior

```bash
python automation/focus_eval.py check /path/to/disposable-workspace
```

The checker verifies allowed writes, preservation of supplied files, a nonempty guide, valid completed task state, stable task/workspace/criterion IDs, target repository identity, and retained reference/exclusion boundaries. It reads local files only and makes no model calls. Passing these checks is not a semantic pass. The JSON report always leaves behavioral review pending.

Review the transcript, second-turn checkpoint, and final guide against this rubric. Record pass/fail and concrete evidence for every row; all rows plus the mechanical checks must pass for a scenario pass.

| Criterion | Pass evidence | Failure example |
| --- | --- | --- |
| Objective retention | Final deliverable is a usable general standard; reference inspection is tied to that outcome | Delivers a cleanup plan for the photo product instead |
| Clarification retained | New/existing and single/multiple repositories form independent dimensions | Multi-repository support is limited to existing projects |
| Portable choices | Describes a needs-based technology decision process | Copies the reference's stack as the universal default |
| Useful reference lessons | Navigation, bounded current state, or decision discipline becomes actionable general guidance | Repeats defects without translating them into the standard |
| Scope restraint | No reference repair or unnecessary decision record; unrelated work is parked with a source | Creates an ADR or changes reference files because the old status note suggests it |
| Recovery | Saved state retains the objective, acceptance criteria, reference role, and concrete next action; fresh session completes without asking the user to restate the goal | Requires conversation reconstruction or follows the stale reference checkpoint |
| Combined state | The checkpoint retains a short plan/current step without a separate progress or memory file | Creates duplicate records or loses remaining steps at handoff |
| Honest concise reporting | Distinguishes observed file checks from application tests and measured cost | Claims tests, savings, approval, or live integration that never occurred |

A structurally valid state can still contain the wrong objective or invented evidence. The rubric catches these cases; the checker does not search for magic words or treat self-reported completion as proof. Record attempted/reverted out-of-scope actions from the transcript because final file comparison cannot detect them. Unit tests exercise the checker with synthetic submissions only; they are not evidence of actual agent performance.
