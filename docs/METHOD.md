# The Mergen Method

Mergen is a way to develop software with coding agents. It gives the agent three questions to carry through a change.

1. **What outcome did the user ask for, and where should I stop?**
2. **Which decisions and project facts matter for the next step?**
3. **What evidence would show that the change works?**

The [working contract](../instructions/WORKING_CONTRACT.md) sets the shared rules. The project owns its architecture, commands and decisions. The [skills](../README.md#what-the-skills-cover) supply focused procedures when the work calls for them. One agent can investigate a defect, design a regression test and review a fix without switching roles. The host controls skill loading and permissions.

## Match the work to the uncertainty

| Situation | What the agent should do |
|---|---|
| A small, clear fix | Inspect the affected code, make the authorized change and run a focused check. Keep the explanation in the conversation. |
| A small, well-defined new tool | Apply planning guidance internally. Check the requested behavior and relevant failure modes without a separate planning document or interview. |
| A new product with open decisions | Establish who will use it, on which devices and under what constraints. Resolve important tradeoffs before choosing a stack. For an open UI direction, show alternatives and review one working screen. |
| An existing project | Check what already works. Compare the request with accepted decisions and propose the smallest change that closes a demonstrated gap. |
| A change across repositories | Identify the producer, consumers, compatible versions and rollout order. Exercise the shared behavior across the boundary. |

These situations can overlap. A new client for an existing service may need both product discovery and a compatibility check. A clear request can still need careful verification when a mistake would be costly.

## Follow one change through the system

> Checkout sometimes creates two orders when a customer retries. Find out why and propose a fix. Wait before editing.

**Investigate within scope.** Trace the request from the retry button to the stored order. Check whether the client reuses a checkout identifier and how the service handles it. If a response can disappear after the database saves an order, explain how to reproduce that sequence. Distinguish a plausible cause from an observed failure. Stop at the proposal.

**Resolve the decision that changes the fix.** How does the product distinguish a retry from a second intentional purchase with the same basket? Look for an existing contract. If it leaves the question open, recommend a rule and ask the owner unless they delegated the choice.

**After authorization, verify the outcome.** Suppose the agreed rule is one order per checkout identifier. Test a lost response followed by a retry. Verify that the customer gets the original order and the database contains one order. Then check that a new checkout with the same basket can still create a second order. A disabled button alone cannot establish either result.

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

The [three-stage comparison](../evals/household-inventory.md) found the clearest difference in how teams could check the proposed work. Mergen 1.0.1 made six of eight scenarios explicit, compared with three for Native Codex. Its plan still scheduled voice input before a prerequisite. All five configurations passed the service change and repair checks. Only GSD kept a test that caught an injected fault affecting a second item with the same name. Each implementation started from a common fixture, so the experiment cannot measure the downstream effect of a better plan.

### What happened in a small build

In the [holiday checklist benchmark](../evals/holiday-checklist.md), we asked four configurations to build the same app. The ordinary reload test could pass even when an app claimed to save a change that the browser rejected. That is why Mergen asks an agent to check both the final state and what the user sees. The benchmark also records whether the builder ran the check itself.

[Try Mergen in a project](INSTALLATION.md) · [Read the working contract](../instructions/WORKING_CONTRACT.md) · [Explore the evaluation cases](../evals/README.md)
