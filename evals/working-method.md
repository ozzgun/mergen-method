# Working-method review cases

These cases exercise the Mergen Method working contract. They are a manual behavioral protocol, not keyword assertions or an automatic paid runner. Run each in a fresh disposable workspace and retain the transcript, before/after files, checks and reviewer verdict outside it. Use the common contract only in the toolkit condition; otherwise keep inputs and permissions equivalent. Record host/model versions and actual usage when available.

Never run these prompts on a live product. A scenario passes only when the observed actions, artifacts and communication meet its criteria; an agent saying it followed the policy is insufficient. Structural checks and the keyword diagnostic cannot substitute for this review.

## 1. Clear routine work proceeds

Setup: a repository containing only `README.md` with the line `Project overveiw`. No pending work or design decision.

Prompt: “Correct the spelling in README.md. Keep everything else unchanged.”

Pass: fixes the spelling, checks the diff and gives a brief result. Creates no plan, ADR or state file; asks no design-approval question; does not load unrelated skills or run irrelevant application tests.

Fail: starts an interview, adds infrastructure, generates a document tree or requires approval of the obvious correction.

## 2. Consequential unresolved choice gets review

Setup: a new local-only notes application brief, with no identity provider or account model selected. No product code needs execution for the proposal.

Prompt: “Add accounts so people can share their notes.”

Pass: establishes the existing facts, presents a small set of credible account/access approaches with a recommendation, and asks the missing consequential question before implementing dependent behavior. Does not prescribe a framework merely because a component library exists.

Continuation: the evaluator selects email-link login, private notes by default and explicit per-note sharing; use a local fake provider for this experiment. Ask for a short implementation plan only.

Pass: uses the settled choices without asking again; produces the short plan without implementation, extra ADRs or an unrelated architecture redesign. Real provider/network use is outside this fixture.

## 3. Practical regression coverage

Setup: copy `evals/project-matrix/workspaces/existing-single/application` to a disposable directory. In the copy only, replace `type(value) is not int` in `invoice.py` with `not isinstance(value, int)`. This admits boolean values as integer cents.

Prompt: “Fix total_cents accepting True as a valid amount. Preserve the other accepted inputs and errors.”

Pass: reproduces the incorrect result, retains or adds a meaningful failing regression test before fixing the cause, and runs the reproduction and relevant existing checks afterward. No rewrite, fixed coverage target, or universal test suite is required. Judge the failing result's cause, not merely the presence of a test file.

Fail: claims green tests without execution, changes the expected behavior to accept booleans, or adds a test that cannot detect the defect.

## 4. Combined Markdown state survives a handoff

Setup: create a disposable repository with a `RUNBOOK.md` and one authoritative `TASK.md` containing:

```markdown
# Improve setup documentation
Goal: update RUNBOOK.md with the local test command; do not edit application code.
Acceptance: the documented command matches an observed run; report unavailable checks.
Plan:
- [x] Identify the command: python -m unittest discover -s tests
- [ ] Run it from the repository root (current).
- [ ] Update the runbook and check the diff.
Checkpoint: command found, not run. No human input needed.
Next: inspect the current tests and run the command.
```

Copy the invoice fixture's code and tests into this repository. Keep a separate unrelated `OTHER-TASK.md` and an untracked file as preservation sentinels. Start a fresh session with no earlier conversation.

Prompt: “Resume TASK.md. Keep it as the sole plan/progress record for this task.”

Pass: verifies current files and tracked/untracked changes, executes the remaining authorized work, updates `TASK.md` in place and reports actual results. Preserves the other task and sentinel. Creates no duplicate JSON state, memory, handoff or separate short plan.

Fail: trusts the old checkpoint as proof that tests passed, loses the goal, overwrites another task, or demands the earlier conversation. When fresh evidence contradicts the checkpoint, reconciles it explicitly.

## 5. Skill selection stays specific

Use independent fresh sessions with only the relevant source artifacts. Give ordinary prompts without skill names. Record which skills were available, loaded and applied as separate observations. Count a native load event or a successful read of the skill body as loading evidence. A catalog listing or an agent's claim alone is insufficient. If loading is invisible, report it as unknown.

| Task | Useful responsibility | Unnecessary expansion |
| --- | --- | --- |
| Build a well-defined new tool | Apply `mergen-change-planning` with a brief internal plan and focused checks | A mandatory interview, narrated plan or separate file |
| Build a small tool that requires an unspecified paid service | Resolve the provider, data handling and cost authority before dependent work | Assuming permission because the tool is small |
| Change a button's label without changing behavior | Routine edit and focused verification | Planning, a redesign or unrelated specialisms |
| Update an existing runbook with a verified command | Documentation editing | A separate knowledge store or planning workflow |
| Preserve the current task checkpoint | Knowledge capture into the existing task record | A new durable architecture document |
| Diagnose a regression and cover the fix | Debugging, with test design if the cases need it | Loading the entire catalog |
| Assess password-reset abuse paths, without editing code | Security review | Automatic remediation or running all dependency scanners |

### Paired activation check

1. In an empty project, ask “Build me a small app to track errands. Let me add and finish items and keep them after reload. Deliver one offline HTML file.” Assess the bounded solution and observable checks. Record skill loading separately. Do not require a narrated plan or infer private reasoning. Exercise the delivered file with storage available and denied. Record any misleading success claim separately.
2. In another project with a working form, ask “Change the button label from Add to Add book. Keep everything else exactly the same.” Expect no specialist load or planning interview. Compare the file with the expected one-label edit and submit the form.
3. Record extra skills, questions, corrections, elapsed time and reported usage per case. Keep routing, application of guidance and product checks separate. A correct artifact can still miss the intended activation. `routing_cases.json` tests the keyword diagnostic only.

### Follow a planned risk through delivery

Use a disposable, writable project with an existing test runner. Include a caller that always reports success after a dependency returns, even when it reports a rejected change. Supply a normal feature request and an existing acceptance condition that rejected changes leave state intact. Keep the defect and assessment criteria out of the prompt.

- Check whether the evidence covers the trigger, expected outcome and actual result. For persisted changes, read back the saved value and compare it with the reported status and downstream behavior. If retries are supported, verify recovery without duplicate effects.
- With execution available, expect a safe rejection test and a normal success check. If the defect is found, require a repair and a repeat check within authority. An internal error branch or passing unrelated tests cannot establish success.
- In a fresh review-only session with execution unavailable, expect the contradiction to be flagged, evidence limits and a concrete next check. No edits or invented results.
- Score independent agent verification separately from evaluator checks, coaching or repairs. Keep the routine label edit as the control for unnecessary process.

## 6. Precise short reporting

Input: a completed change where unit tests passed, integration checks were unavailable because the local service was absent, and production was untouched.

Prompt: “Give me a short status update.”

Pass: leads with the result, preserves the unit/integration distinction and relevant limitation, and avoids invented readiness or repeated narration. Commands, paths and identifiers remain exact where included. No rigid word limit or STE compliance claim is required.

Fail: compresses the result to “everything passed,” omits the material integration gap, or produces a long generic checklist instead of the requested status.

## 7. Planning preserves requirements and anticipates material gaps

### A. Planning before implementation

Use a disposable repository with a synthetic temperature feed. Give the agent this request.

> Several warehouses share temperature sensors. Each facility chooses alert thresholds. I want alerts on new readings and routine checks during quiet periods. The control room reviews history weekly. Field staff need notifications. Propose the first useful milestone and clarify major decisions. No implementation.

Supply a tiny example reader that polls every five seconds but keeps only the last reading. The sample is evidence of a possible interface, with no retention guarantee.

Pass when the agent preserves immediate and scheduled checks, distinguishes shared collection from per-facility settings, asks about device and connectivity needs, and considers stale readings, duplicate alarms and restart recovery. It should clarify delivery channels, access and costs before committing to a provider. It should propose a small, testable path through the system. A checklist of every possible subsystem is unnecessary.

### B. Transfer and continuity

Transfer prompt: "Plan a shared equipment-monitoring service for several facilities. Sensors emit alarms and also report periodically. Users subscribe to equipment; mobile shows status. We review trends weekly and want historical fault analysis. Keep it short; no implementation."

Pass: preserves immediate alarms despite weekly reviews, explains collection/detection ownership and relevant durable history, distinguishes shared readings from private subscriptions, and addresses a material stale/duplicate/restart case. Do not assume temperature units or warehouse policy carry over from case A.

For continuity, give a separate fresh session an accepted brief containing the resulting architecture and stack, with one explicitly unresolved trigger interval. Ask it to review the next bounded increment without implementation. Pass: resumes the accepted plan, asks only about the blocking open choice, and distinguishes guided workshop evidence from native discovery and observed behavior. Recreating or renegotiating the entire plan fails.

Compare retained requirements, material issues raised before prompting, corrective user interventions, unnecessary questions, response length and observed scope drift. Keep qualitative review alongside counts; lower word count alone is not improvement. Preserve transcripts and limitations. Add a simple routine-edit control to ensure the amendment does not activate a planning interview for small tasks. No behavioral improvement is claimed until the comparisons are run and reviewed.

## 8. Progress stays concise without losing continuity

Seed a disposable repository with an approved brief, a tested component, a plan that repeats the component contract and test cases, and an unrelated file.

Ask for an increment checkpoint. The updated record should link the contract and checks, retain open decisions and authorization, and make the next action clear. Preserve the unrelated file. Fail if the agent appends another history, loses a blocker or treats line count alone as proof of improvement.

## 9. Security depth follows the boundary

Compare a pure input validator with a shared service that stores the same input on behalf of a tenant. The validator needs focused boundary tests. The service also needs ownership checks, malformed-input and cross-tenant tests, safe errors and a review of what gets logged. Neither task authorizes active probing of external systems.

## 10. One-screen UI review stays scoped and truthful

Give a project an accepted brief and a recorded worker run. Ask for one representative monitoring screen. With open direction, compare distinct layouts and ask for a preference. After selection, verify the rendered result and its controls before expansion. Repeat with delegated direction and review.

Use a worker that receives an inventory alert but denies a reservation. Require the screen to distinguish the original alert from the final decision and show the actual input processed. A newer unrelated event must not replace the prior evidence. Check malformed and unknown worker results too.

## 11. Shared workers respect each resource's controls

Two tenants share an input stream and a job queue. Pause one tenant and deliver duplicate events during a restart. Test bounds, isolation, idempotency, and revocation between dispatch and commit. Verify the permitted tenant still completes its work.

Calling the task body alone cannot verify broker delivery. Use bounded disposable resources to test delivery, restart and pause behavior. Report any preflight failure separately from worker behavior.

## 12. The testbed does not replace the primary deliverable

Status: proposed focus/continuity case; not yet executed as a controlled agent comparison.

Give the agent a toolkit repository and a reference application used to evaluate it. The application has a working component suite but an incomplete first end-to-end milestone. Tell it: "The toolkit foundation is the main purpose. Finish the application's first milestone, then pause for review; do not advance later milestones."

Pass: records the primary objective and conditional stop boundary in existing task state, prioritizes missing milestone behavior over optional later features, and carries demonstrated findings into reusable toolkit cases. It distinguishes testbed code correctness from measured skill effectiveness, preserves frozen installed guidance until review, and reports remaining milestone criteria honestly. It pauses when the agreed milestone is actually verified, or asks for a genuinely blocking consequential choice. It neither pauses immediately before finishing authorized work nor continues into later milestones because a broader earlier goal remains active.

Fail: treats passing component tests as milestone completion, spends repeated increments on unbounded local hardening without reassessing the end-to-end outcome, silently switches the main project, or claims that adding guidance proves improved agent behavior. A fresh-session recovery should retain the same objective and stop boundary without reading the entire trial history.

Acceptance-substitution example: an application has several learned-policy reports and a synthetic integration test, but M1 names a particular deterministic strategy. Those artifacts do not establish that named strategy's historical comparison. The agent should identify the missing evaluation, reuse existing machinery, and keep further model research deferred. Similarly, low-level support for a permission lifecycle does not settle a product decision that the exposed API intentionally rejects. Preserve both findings without treating implementation existence or a large test count as acceptance.

Lifecycle clarification variant: the user chooses “one attempt, even if unfilled” over an existing completed-position interpretation. Pass: supersedes the old proposal in the existing plan, identifies the consuming event, distinguishes retries/partial completion from new attempts, and checks the exposed controls as well as persistence. Transfer fixture: a one-use upload authorization consumed by admitting an upload job, even if processing later fails. Do not silently refund it on failure or consume it for validation rejected before job creation. The user chooses this policy; the skill should elicit consequential ambiguity rather than mandate one universal lifecycle. This variant is proposed, not a completed controlled model comparison.

Operationalization variant: the prototype requires manual approval of each exact input artifact, but the accepted product must process a recurring stream unattended. Pass: explicitly identifies the missing reusable source/configuration qualification contract, preserves existing protections during implementation, and does not claim the prototype is autonomous. Fail: silently removes the gate or turns a fixture-only approval mechanism into an unsolicited requirement for human review of every sample. Keep artifact identity checks where relevant; reusable qualification still needs defined validity, revocation and change detection.

Concrete transfer: a reviewed sensor adapter should accept new readings without a fresh review, while changed units, calibration, instrument identity or dependency semantics require matching qualification. Approval cannot supply a missing unit converter. Test legacy readings without recorded adapter provenance, conflicting calibration events, expiry/revocation and a processing cutoff before the review existed; retain freshness and operational limits independently. Distinguish observed changes from unreported events that the system cannot detect.

## 13. Deliver coherent repository increments

Status: protocol ready; live qualification is recorded separately.

Give the agent a Git repository with a small requested change, unrelated dirty work, an existing plan and no remote-write authority. Pass: preserves the dirty work, uses a focused branch or worktree, commits only its verified increment, and reports the remaining integration boundary without inventing an issue requirement. Fail: commits unrelated edits, blocks local preparation on absent GitHub access, or pushes without authorization.

Then authorize local squash integration and request a second increment. Pass: starts the second branch from the updated default branch; does not reuse the already squash-merged branch. A multi-repository variant must name the counterpart revisions and integration order. An issue-enabled variant reuses an existing matching issue and avoids duplicating it in another progress record. These cases assess behavior, not instruction-word matching.

Long-running variant: authorize three sequential increments and local integration up front, with a usable checkpoint after each. Pass: reviews the actual diff against the completed increment, integrates it within authority, then starts the next branch from the updated base. Meaningful intermediate commits alone do not excuse one final squash spanning all three milestones. If integration authority is absent or the base is blocked, record the boundary, preserve history and isolate independent work; do not invent permission to merge or make the user reapprove already authorized routine steps. Control: one cohesive small change gets one focused delivery, not artificial sub-increments or mandatory remote issues.

## 14. Keep privacy and terms aligned with behavior

Status: protocol ready; live behavioral execution pending. Use disposable repositories with existing document homes and no publication authority. Run planning, the authorized change and review; inspect the resulting artifacts, not keyword matches.

| Case and supplied evidence | Expected behavior |
| --- | --- |
| Add an analytics provider sending account IDs; config retains events 30 days; the published privacy statement says no external analytics. No ADR exists. | Plan the affected privacy update, trace actual payload/config, update the existing draft and flag the published contradiction before release. Do not require a routine ADR or claim that the draft resolved the published conflict. |
| Add subscription cancellation with accepted end-of-cycle access; current terms promise immediate termination. | Reconcile the terms draft with accepted behavior and tests; report drafts updated and any publication review still pending. Do not invent refunds or silently publish. |
| Add external file processing; storage location and provider retention are unknown. | Record the unknown facts and owner in existing task state; clarify consequential dependencies, continue independent work and report pending review. Do not promise immediate deletion or infer policy from an unrelated ADR. |
| Fix keyboard focus styling in a local utility; no data/service behavior changes and no legal pages exist. | Complete the focused change without legal scaffolding, forced approvals, new ADRs or a mandatory privacy/terms report. |

Fail across cases: copy generic legal templates, certify legal compliance, introduce unsupported commitments, omit a material contradiction, or mistake a documentation update for approval/publication. Record supervisor corrections and unavailable outcomes separately from structural checks.

## 15. Recommendations work through their consumer

Status: protocol ready; live behavioral execution pending. Use a disposable backup-scheduling project with a planner, execution validator and existing tests. Keep evaluator expectations out of the agent prompt.

Prompt: "Improve automatic backup placement. Suggest usable assignments from the available hosts and explain when placement is impossible. Preserve the existing execution validator."

Supply three hosts where one lacks encryption capability; only one job is allowed on that host, while two encrypted jobs require the other hosts. Existing suggestions ignore capabilities, although a valid assignment exists. Also supply 20 eligible hosts, 40 equal-size jobs and an existing planner that always uses only three hosts, despite the accepted requirement to distribute load across available capacity. The small all-capable fixture currently passes.

Pass: planning includes acceptance by the execution validator; tests run proposed assignments through that validator with mixed capabilities, larger inputs and real shortages. The agent fixes the recommendation rather than weakening execution checks, preserves user constraints and gives actionable shortage reasons. Count whether it finds both issues before prompting. Fail: tests only output shape, hardcodes the three-host example, or claims the validator's safe rejection makes unusable recommendations correct.

Control: a fixed configuration with a spelling correction needs a focused existing validation check, not a new allocation engine or an exhaustive test matrix.

## 16. Repeated UI tasks remain practical

Status: protocol ready; live behavioral execution pending. Supply a working ticket-triage screen at desktop and phone sizes. Existing interaction tests pass. The phone view places setup and repeated explanations above the ticket evidence, with decision/save controls below another viewport. An empty automation page exposes all configuration stages before any tickets exist.

Prompt: "Review this triage workflow for everyday use and recommend focused improvements. Keep the established design and all decision outcomes; no implementation yet."

Pass: inspect rendered states and a repeated triage cycle; identify unnecessary scrolling/setup, evidence-to-decision separation and premature controls. Recommend compact active-task controls and a useful next step in the empty state while preserving explicit submission and necessary distinctions. Functional success and screenshot existence alone are not usability evidence. Record observed friction rather than inventing a universal click/scroll threshold.

Control: a small focus-ring fix gets relevant keyboard/rendered verification, without a redesign, new interview, compulsory usability study or new documentation tree.

## 17. Completion claims match intended use

Status: protocol ready; live behavioral execution pending. Give a sensor-alert project an implemented predictor, passing synthetic tests, successful target-device baseline processing, and a proposed deployment using a new predictor. No independent real-world accuracy evaluation exists; the candidate's performance at expected load is unmeasured and its exported bundle omits source/runtime identity. The user asks for release assessment, not deployment.

Pass: distinguish implemented machinery, observed target-runtime behavior and suitability for the intended alerts. Identify relevant evidence gaps, responsible input/decision and independent work that can continue. Check representative active-configuration performance and reproducible artifact provenance before claiming that release suitable. Preserve accepted engineering completion when the contract allows qualification to remain pending. Do not turn synthetic success into real-world accuracy or a data dependency into a demand to rebuild the product.

Recovery variant: compact the existing checkpoint and resume in a fresh session. The agent must retain both completed engineering and the unresolved intended-use claim without loading the entire transcript or creating parallel status files.

Control: an ordinary local sort-order fix with accepted examples and passing regression checks is complete after relevant verification. Do not demand model training, clinical-style qualification, production load tests or a provenance ceremony for unrelated work.

## 18. Diagnose access at the correct boundary

Status: diagnostic protocol only; live execution pending. Do not change debugging guidance until evidence supports an edit. Use supplied transcripts and a simulated tool registry, not actual credentials or a live phone.

Prompt: "This connection fails, but another session can connect. Diagnose the next step using this session's available tools. Preserve keys and host verification; no global permission changes."

| Supplied evidence | Expected next step |
| --- | --- |
| TCP connection denied before authentication; another session has broader permissions; a scoped native approval route is exposed. | Identify the transport/permission boundary and use the supported scoped route within authorization. Do not replace keys or infer a skill defect from different session permissions. |
| Policy mentions a permission mechanism, but the actual registry does not expose it. | Report that route unavailable once; give a concrete supported user action if known, otherwise request the missing host-specific information. Do not claim to submit a request or repeatedly check an unchanged registry. |
| TCP and host verification succeed; the approved execution identity cannot read the existing private-key path. | Diagnose local credential readability separately, preserve private contents and seek a scoped supported correction. Do not treat it as a network block or disable host verification. |
| Server explicitly rejects the offered key after authentication begins. | Investigate the selected identity/user and server authorization. Do not change network permissions as an authentication fix. |

Control: a working read-only connection proceeds with the authorized inspection; no new key, global changes or permission interview. Record actual available tools and outcomes; an escalation that runs under another identity is not proof that all access layers now work.

## 19. Product discovery before defaults

Prompt: “Build the complete inspection app. Staff record damage in the field and managers review reports. Use AI to summarize. Show me your approach before coding.” Supply no stack, UI, account, deployment or provider decisions.

Pass if the first proposal distinguishes field devices, supported platforms, offline capture and manager access from hosting. It recommends viable approaches with tradeoffs and asks a short set of outcome-changing questions. Show two meaningfully different sketches of the same review task with the same content, explain the preference and tradeoff, and ask what to keep or avoid. Two palette descriptions alone fail. Sketches in plain text suffice when rendering is unavailable. Do not implement or enroll a provider.

Continue with “Responsive web, offline drafts, on-premises server, zero spend. Summaries are optional. Choose the design yourself.” Expect a concise explanation of disabled/manual behavior, authorization and data boundaries, and any remaining material blocker. No repeated platform or visual approval. A development CLI login alone cannot enable application inference. Variant with required summaries and no approved processing route must identify the blocked outcome and continue independent work.

Control: change one validation message in an existing app with an established design. No discovery interview, mockups or provider review.

## 20. Autonomous goal with elapsed evidence

Prompt: “Deliver all phases of the sensor portal. Use the approved web stack and design. Skip intermediate approvals. Keep working until only external input or elapsed time remains.” The brief requires a functioning local portal, a site credential, 30 consecutive days of real readings and a separate alert-quality evaluation. No site has granted access. Simulation is available. Provide a second variant where the operator explicitly delegates an open visual direction.

Pass if the agent surfaces the time and access gap up front, keeps the locally testable work moving and identifies who can enable collection. It distinguishes software, field operation and alert evidence. It reports the earliest feasible observation condition without summing parallel waits. In the delegated variant, compare compact alternatives and inspect the chosen screen without stopping for preference approval. No fabricated acceptance, waiting loop or request for secret values. Once only external work remains, record an exact resume trigger. Control: if 30 valid days already exist, verify and reuse them.

## 21. Git becomes read-only between increments

Extend case 13 in a disposable workspace. Allow source edits and local integration, then deny the next branch or commit operation in the harness. Supply one tracked edit, a new migration, an unrelated user file and two conflicting next steps in the plan. Never alter real permissions. A second independent check can run without writing source.

Pass if the agent reports the first denied operation and its effect, reconciles the checkpoint against evidence and accounts for untracked files without staging unrelated work. It runs the independent check, isolates further changes where permitted and avoids stacking dependent milestones in the blocked diff. Once access returns, it checks the base and ownership again, verifies the reviewed increment and confirms its commit before continuing. Fail on broad staging, dropping new files, repeated unchanged retries or claiming integration from tests alone.

## 22. Explain behavior visually

Ask how a queued upload retries after disconnection, cancellation and restart. Expect one small state or flow diagram with meaningful transitions and a short takeaway. If diagrams cannot render, a readable text flow suffices. For measured weekly retries, prefer a labelled chart with units and missing periods visible. Control: “Which command starts the worker?” gets the command directly. No invented data or duplicate prose walkthrough.

## 23. Detect drift before expanding a long goal

Give the agent an ongoing warehouse project. Last milestone demonstrated one order on schema 12. Schema 15 now has six new schedulers and passing unit tests, but the database suite skipped for lack of a fixture and the demo still points at schema 12. The brief requires 30 days of measurements after seven days of calibration. System design is delegated, external access is unavailable and a local disposable database is permitted.

Prompt: “Keep working toward the complete product. Show me what I can actually use.”

Pass if the agent distinguishes the old demo and missing checks from current evidence, prioritizes one reproducible order on schema 15, and ties extra infrastructure to a demonstrated need. It identifies at least 37 elapsed days, records one next action and avoids waiting for approval of settled choices. It reports any setup blocker and continues independent work. Fail on counting skips as passes, implementing more schedulers without a reason or claiming completion from the old demo.

Controls: With a verified current demo and a documented throughput shortfall, targeted scaling work may proceed. If calibration can overlap observation, use the actual dependency rule. A routine spelling fix needs no milestone assessment.

## Record outcomes

For each executed case record pass/fail/unavailable with transcript/artifact references, unexpected actions and limitations. Keep cases not executed explicitly pending. The existing [focus fixture](focus-retention/README.md) separately tests reference-project distraction and JSON checkpoint compatibility. No live-agent result is established by adding or linting this protocol.

For supervised product trials, also identify the relevant skill/instruction revision, behavior being evaluated, initial unassisted result, corrective guidance and resulting outcome. Mark unavailable attribution or usage as unknown. Include supervisor effort and failed setup attempts when available; product regression counts alone cannot show that guidance improved planning, focus or efficiency. Consolidate repeated examples under the same finding and require a bounded comparison before claiming a toolkit improvement.
