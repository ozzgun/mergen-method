# The Mergen Method

Mergen is a way to develop software with coding agents. It gives the agent three questions to carry through a change.

1. **What outcome did the user ask for, and where should I stop?**
2. **Which decisions and project facts matter for the next step?**
3. **What evidence would show that the change works?**

The [working contract](../instructions/WORKING_CONTRACT.md) sets the shared rules. The project owns its architecture, commands and decisions. The [skills](../README.md#what-the-skills-cover) supply focused procedures when the work calls for them. One agent can investigate a defect, design a regression test and review a fix without switching roles. The host controls skill loading and permissions.

## The MERGEN principles

**Map · Examine · Resolve · Grow · Evaluate · Note**

MERGEN is a reminder of six engineering habits. Scale them to the work and revisit them as evidence changes. A small fix can fit in one exchange. The method requires no separate roles, approval gates or documents for each principle.

Consider the [checkout example](../README.md#what-changes-in-practice).

> Checkout sometimes creates two orders when a customer retries. Find out why and propose a fix. Wait before editing.

| Principle | Purpose | How it applies to checkout |
|---|---|---|
| **Map** | Identify the intended outcome and where to stop. | Explain the duplicate and propose a fix. Wait for approval before editing. |
| **Examine** | Check existing behavior and constraints. | Trace the retry from the button to the stored order. Check whether the client reuses a checkout identifier. Distinguish a suspected lost response from a reproduced failure. |
| **Resolve** | Settle decisions that affect correctness or risk. | How does a retry differ from a second purchase of the same basket? Check the existing rule. If the choice is open, propose one order per checkout identifier and ask the owner unless they delegated it. |
| **Grow** | Build in small, working increments. | After approval, handle a retry end to end so it returns the original order. |
| **Evaluate** | Verify the outcome and failure handling. | Drop the first response after saving. Retry and check the returned order and database count. A new checkout with the same basket must still create a second order. |
| **Note** | Preserve essential knowledge and the next step. | Record the agreed rule, what passed and which client still needs a check. See the [example checkpoint](#keep-long-tasks-recoverable). |

## Match the work to the uncertainty

| Situation | What the agent should do |
|---|---|
| A small, clear fix | Inspect the affected code, make the authorized change and run a focused check. Keep the explanation in the conversation. |
| A small, well-defined new tool | Apply planning guidance internally. Check the requested behavior and relevant failure modes without a separate planning document or interview. |
| A new product with open decisions | Establish who will use it, on which devices and under what constraints. Resolve important tradeoffs before choosing a stack. For an open UI direction, show alternatives and review one working screen. |
| An existing project | Check what already works. Compare the request with accepted decisions and propose the smallest change that closes a demonstrated gap. |
| A change across repositories | Identify the producer, consumers, compatible versions and rollout order. Exercise the shared behavior across the boundary. |

These situations can overlap. A new client for an existing service may need both product discovery and a compatibility check. A clear request can still need careful verification when a mistake would be costly.

## Keep long tasks recoverable

At each milestone, ask what a user can do now, which checks actually ran and what remains unproven. When work grows without a usable result, return to the smallest end-to-end demonstration that would close the largest gap.

For substantial work, update the [existing plan or task record](TASK_STATE.md). A compact checkpoint for the checkout example might read like this.

> **Decision** — A retry reuses the checkout identifier. A new purchase gets a new one.
>
> **Verified** — The service integration test stored one order after a retry and two after a separate purchase.
>
> **Remaining** — The mobile retry path has only been tested against a mock.
>
> **Next** — Drop the first response in the test environment and verify the mobile client reuses the identifier.

A new session can use this checkpoint to find the relevant files and checks. It should confirm the revision, inspect tracked and untracked work, and check whether the evidence still applies. Keep enduring decisions in their [authoritative home](WORKING_CONTRACT.md#choosing-skills). A second memory file or a transcript adds little here.

## How Mergen compares with BMAD and GSD

All three approaches address the risk of losing intent as work grows. They differ in how they organize decisions and carry context into implementation.

| Question | BMAD Method | Mergen Method | GSD Core |
|---|---|---|---|
| How does planning scale? | Clear changes can go straight to a build. Larger efforts can use coordinated product, UX and architecture planning. | Clarify consequential gaps, reuse settled decisions and choose a verifiable next step. | Divide work into phases and plan tasks around dependencies and available context. |
| Where does expertise come from? | Specialist personas and skills support different activities. | An agent selects relevant skills within its existing role. | An orchestrator assigns bounded tasks to specialized agents. |
| What carries decisions forward? | Tickets hold specifications and link to shared design documents. | An existing plan holds the checkpoint and links to project records. | Phase plans and state files in `.planning/` supply context for later steps. |
| How is context managed? | Start from the relevant ticket and its references. | Read the minimum relevant material and expand when evidence requires it. | Give execution agents fresh context for their assigned work. |

The comparison describes documented workflows as of December 2026. See [How BMad Works](https://docs.bmad-method.org/start/how-bmad-works/) and [GSD Core](https://github.com/open-gsd/gsd-core#readme), including its [context engineering guide](https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/context-engineering.md). These design differences alone establish no ranking for cost, speed or quality.

### What happened in the household inventory benchmark

In the [three-stage comparison](../evals/household-inventory.md), the Mergen 1.0.2 project plan made seven of eight scenarios explicit, compared with six for 1.0.1 and three for Native Codex. Both Mergen plans scored 16.25/20. The newer plan added a measurable speech target but still omitted a direct check for unauthorized photo access.

All six configurations scored 100/100 for lending. Mergen 1.0.2 and GSD scored 300/300 for repairs. Their tests checked that moving one charger left the other charger with the same name in place. A separate [failure check](../evals/mergen-1.0.2.md#additional-failure-checks) showed why the score needs context. The 1.0.2 project repair could report a successful edit even when the database skipped the location update. Check the saved location, revision and response together.

The isolated global run scored 18/20 for planning, 100/100 for lending and 300/300 for repairs. It required temporary skill links. In [two later Windows comparisons](../evals/mergen-1.0.2.md#windows-planning-follow-up) without those links, each scope led once.

### Why the project contract stays in a file

In [nine fresh planning sessions](../evals/mergen-1.0.2.md#how-the-contract-loads), all three standard project builders read the contract. Embedding it at startup gave more consistent scores, but the standard project plans scored higher on average. The most useful finding concerned delivery. In the third round every plan acknowledged a secure connection requirement, then scheduled setup after voice input. A plan should place each prerequisite before the first milestone that depends on it.

### What happened in a small build

In the [holiday checklist benchmark](../evals/holiday-checklist.md), we asked four configurations to build the same app. The ordinary reload test could pass even when an app claimed to save a change that the browser rejected. That is why Mergen asks an agent to check both the final state and what the user sees. The benchmark also records whether the builder ran the check itself.

[Try Mergen in a project](INSTALLATION.md) · [Read the working contract](../instructions/WORKING_CONTRACT.md) · [Explore the evaluation cases](../evals/README.md)
