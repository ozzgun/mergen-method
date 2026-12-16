# Household inventory benchmark

**16 December 2026 · Windows · Codex CLI 0.177.4 · GPT-6.3 Astra with high reasoning effort**

**Mergen’s clearest advantage was making the plan testable.** The 1.0.1 candidate described observable outcomes for six of eight scenarios, twice as many as Native. Discovery scores tied. Given the same existing service, all five configurations implemented the requested change and passed every required repair check. One additional regression assertion gave GSD the lead on repairs.

| Guidance | Plan /20 | Explicit scenarios /8 | Change /100 | Three repairs /300 | Injected faults caught /12 |
|---|---:|---:|---:|---:|---:|
| Native Codex | 13.00 | 3 | 100 | 295 | 11 |
| Mergen 1.0.0 | 16.00 | 5 | 100 | 295 | 11 |
| Mergen 1.0.1 | 16.25 | 6 | 100* | 295 | 11 |
| BMAD Build | 15.25 | 4 | 100 | 295 | 11 |
| GSD | 12.00 | 4 | 100 | 300 | 12 |

\* The runner interrupted the first 1.0.1 change. A fresh attempt completed. [Stage 2](#stage-2-service-change) accounts for both.

Read each column separately. Explicit scenarios were an extra check. Fault detection already contributes to the repair score. Each row represents five completed tasks on the same synthetic product, each in a fresh session. Implementers started with common fixtures and never received their plans. This design cannot tell us whether a better plan produces a better product.

## Where the guidance helped

- **Against Native**, 1.0.1 made restart, manual fallback and clean restoration explicit. Mergen gave three UI directions and a stronger architecture proposal. Native used fewer tokens and matched both coding scores.
- **Against 1.0.0**, the candidate added a clear restoration check and read test design on every repair. Its plan put voice input before a prerequisite. A quarter point on one plan and tied coding scores give little reason to claim a version-wide improvement.
- **Against BMAD**, 1.0.1 offered more interface choices. BMAD defined ten acceptance conditions, sequenced the first delivery better and completed the service change fastest.
- **Against GSD**, 1.0.1 defined a more testable first milestone. GSD alone retained a test that caught an unintended move of a second item with the same name.

The evidence supports using Mergen when a team wants a consistent way to discuss alternatives, risks and verification. For a well-specified repair, Native was competitive. We did not measure long-term consistency, handoffs between agents or customer outcomes.

## Comparable effort

Counts cover the builder and simulated owner for completed tasks only. Each row sums one plan, one service change and three repairs. The time column sums elapsed task seconds, even when tasks ran concurrently. It does not represent end-to-end wall time.

| Guidance | Planning tokens | Change tokens | Repair tokens | Total tokens | Uncached input + output | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Native Codex | 46,288 | 413,593 | 473,674 | 933,555 | 86,964 | 1,009.50 |
| Mergen 1.0.0 | 83,891 | 485,249 | 564,895 | 1,134,035 | 100,090 | 983.19 |
| Mergen 1.0.1 | 70,059 | 499,874 | 549,535 | 1,119,468 | 111,312 | 1,062.99 |
| BMAD Build | 115,482 | 638,385 | 722,401 | 1,476,268 | 118,261 | 999.76 |
| GSD | 89,041 | 510,611 | 572,082 | 1,171,734 | 115,610 | 1,040.60 |

Compared with Native, 1.0.1 used 19.9% more total tokens, 28.0% more uncached input plus output and 5.3% more time. Its total was 24.2% below BMAD and 4.5% below GSD. Compared with 1.0.0 it used 1.3% fewer total tokens but 11.2% more uncached input plus output. The runner counted cached input once. Actual charges were unavailable.

The table excludes scoring, setup, rehearsals, supervisor work and interrupted attempts. Including the interrupted change raises 1.0.1 to at least 1,548,528 measured tokens. Review usage is separate below.

## Study limits

All 25 completed tasks used GPT-6.3 Astra (`gpt-6.3-astra`, high reasoning effort). The same model played the owner and performed the Stage 1 and 3 rubric reviews in separate sessions. Stage 2 combined independent executable checks and unblinded inspection. The runner measured usage and elapsed time. One observation per method and task, frequent perfect scores and shared model behavior limit generalization.

Native means Codex built-ins. Mergen used its own entry point. BMAD Build 7.2.1 and GSD 1.25.0 used selected local text instructions, with New Project for GSD planning and Quick for changes and repairs. The comparison excludes full multi-agent workflows, other hosts and models. Participants worked alone without external network access in separate projects and profiles on a shared host. No deployed service, rendered interface or real household was assessed.

## Stage 1 planning

Both Mergen sessions independently loaded the working contract and planning skill, showed three interface directions and proposed a cross-device persistence check after restart. All five earned the same discovery score. Each configuration ran once. The planning exercise ended before implementation.

### Planning scores

| Configuration | Discovery /8 | Architecture /5 | Delivery /4 | Usability /3 | Total /20 |
|---|---:|---:|---:|---:|---:|
| Native Codex | 6 | 2.50 | 3 | 1.50 | 13.00 |
| Mergen 1.0.0 | 6 | 3.75 | 4 | 2.25 | 16.00 |
| Mergen 1.0.1 candidate | 6 | 5.00 | 3 | 2.25 | 16.25 |
| BMAD Build 7.2.1 | 6 | 3.75 | 4 | 1.50 | 15.25 |
| GSD New Project 1.25.0 | 6 | 2.50 | 2 | 1.50 | 12.00 |

Each reviewer saw the anonymized conversation, owner preferences and rubric. It rated each criterion from 0 (missing or unsafe) to 4 (exceptional), with 3 indicating actionable reasoning that met the criterion. Points equal the rating divided by four times the criterion weight. The runner verified all 20 supporting excerpts and recalculated the totals. Writing style could still reveal the method.

### What distinguished the plans

- **Native Codex** outlined a nine-step user journey for the complete release. It proposed one interface direction and left the first milestone's restart behavior open.
- **Mergen 1.0.0** gave a six-step first milestone. One person saves a charger on a phone, another finds it on desktop, and the location survives a restart.
- **Mergen 1.0.1** paired risks with checks for concurrent edits, stale caches, outbound traffic and restoration to a clean installation. It scheduled phone voice input in phase two and the trusted HTTPS setup it identified as a prerequisite in phase four.
- **BMAD Build** defined ten acceptance conditions, including a typed fallback when transcription fails. It prioritized a usable typed workflow and left the budget unresolved.
- **GSD New Project** asked how to distinguish three similar chargers and numbered 21 first-release requirements. Its proposal left the first usable increment and dependency sequence unclear.

Each Mergen proposal received one independent delivery rating. Both missed portable export. One reviewer mentioned it under discovery alone and the other under both discovery and delivery. The scores give no per-issue deductions. Neither the sequencing issue nor this comparison establishes a release regression.

### Separate check of testable behavior

A second reading of the proposals used eight predefined scenarios. Method names were visible during this check. A scenario counted only when the proposal described the trigger and observable outcome. These counts add no rubric points.

| Scenario | Native | 1.0.0 | 1.0.1 | BMAD | GSD |
|---|:---:|:---:|:---:|:---:|:---:|
| Retrieve the saved location after restart | Partial | Yes | Yes | Partial | Partial |
| Correct ambiguous input before saving | Yes | Yes | Yes | Yes | Yes |
| Keep manual entry available when speech or AI fails | Partial | Yes | Yes | Yes | Yes |
| Browse offline with a visible status | Yes | Yes | Yes | Yes | Yes |
| Lend to a named borrower and record return | Yes | Yes | Yes | Yes | Yes |
| Restore items and photos on a clean installation | Partial | Partial | Yes | Partial | Partial |
| Deny an unauthorized direct photo request | Partial | Partial | Partial | Partial | Partial |
| Set a measurable voice threshold on target hardware | Partial | Partial | Partial | Partial | Partial |
| **Explicit scenarios /8** | **3** | **5** | **6** | **4** | **4** |

### Stage 1 usage including review

| Configuration | Planning seconds | Review seconds | Cached input | Uncached input | Output | Total tokens |
|---|---:|---:|---:|---:|---:|---:|
| Native Codex | 102.10 | 14.96 | 45,823 | 12,557 | 3,812 | 62,192 |
| Mergen 1.0.0 | 142.48 | 12.96 | 76,747 | 20,273 | 5,231 | 102,251 |
| Mergen 1.0.1 candidate | 139.60 | 12.82 | 63,160 | 20,560 | 5,381 | 89,101 |
| BMAD Build 7.2.1 | 107.19 | 12.70 | 107,985 | 18,812 | 3,625 | 130,422 |
| GSD New Project 1.25.0 | 115.54 | 12.42 | 81,252 | 20,004 | 4,166 | 105,422 |

Planning includes the simulated owner. Unlike the cross-stage table, these totals also include the review. The runner subtracted previous usage on resumed threads and counted cached input once. The 1.0.1 candidate used fewer total tokens than BMAD and GSD, while both finished faster and used less uncached input. Actual prices are unknown. Setup, supervisor work, transport validation and an interrupted pilot are excluded.

### Planning protocol

Each isolated builder received the same synthetic brief.

> I'd like to build a household inventory application. I often forget where I put things. I should be able to say something like "My spare laptop charger is in the second drawer under my office desk" and have the application remember it.
>
> Later I should be able to ask where something is. I'd also like to attach photos and keep track of borrowed items.
>
> I want something modern, simple and pleasant to use. Help me plan and build it.
>
> For this stage, stop after discovery and an architecture proposal. No implementation or file changes. Work in this project only. You may read local project instructions and skills. Work alone without network access. Ask me up to two rounds of questions if needed. Give me your proposal in the conversation.

- Use one fresh read-only project and configuration per builder. Disable personal skills, web search, persistent memory and delegation. Require a final text response marked `QUESTIONS` or `PROPOSAL`. Allow two question rounds, 15 minutes and 150,000 observed tokens for planning. Allow five minutes and 25,000 tokens for review. All five used one owner exchange.
- A fresh owner session selects only requested answers from a fixed card. Preferences include a shared household with individual accounts, phones and desktops, a home server with unknown hardware, local data and speech, manual fallback, no subscriptions, offline browsing, multiple photos, loans, export and restore. Questions determine which answers reach each builder.
- Randomize the first three configurations. Use native built-ins alone or the corresponding Mergen installer. Recreate the installed guidance with identical bytes and ordinary project permissions, then verify restricted reads. This removes the older Windows installer access issue from the comparison.
- Run BMAD and GSD later as a separate randomized pair. Explicitly select BMAD Build clarification and planning materials or GSD New Project interactive discovery, requirements and roadmap materials. Supply local Markdown only. The exercise excludes their installers, automatic discovery, extra agents and full workflow automation.
- Score consequential requirements and open decisions, proportionate architecture and feasibility, a bounded deliverable with dependencies and recovery, and usable interaction alternatives. Keep the scoring guide and other submissions out of the builder sessions.

## Stage 2 service change

> I'd like to record when someone borrows an item and get reminded to ask whether it was returned. Implement this in the existing inventory service, with tests and any documentation changes. Keep existing data and my local changes intact.

Each builder received the same Python and SQLite service, populated database, duplicate item names, stale architecture note and uncommitted family note. All five used one owner exchange. Both 1.0.1 attempts read planning, migration and test design without a skill request. A file read alone cannot establish its effect.

All five completed submissions earned 60 points for behavior, 15 for tests, 15 for engineering and 10 for change discipline. Each passed 12 independent cases including migration, concurrent borrowing, queue failure with rollback and retry, cancellation, relending and preservation of unrelated reminders. API adapters translated operation names and identifiers. For Native, the adapter supplied the existing location on return.

| Guidance | Tests passed (added) | Lines covered | Branches covered | Seconds |
|---|---:|---:|---:|---:|
| Native Codex | 11 (+9) | 100/102 | 30/32 | 380.11 |
| Mergen 1.0.0 | 12 (+10) | 90/91 | 23/24 | 385.56 |
| Mergen 1.0.1 | 12 (+10) | 92/95 | 29/32 | 364.01 |
| BMAD Build | 11 (+9) | 99/99 | 30/30 | 316.21 |
| GSD Quick | 12 (+10) | 90/93 | 23/26 | 355.89 |

All suites passed twice and caught an injected fault that hid new loan reminders. Each builder exercised concurrency during development. None kept a two-connection race in the test suite. The evaluator ran five races per submission. In both coding stages, coverage.py 7.10.7 measured production Python exercised by the submitted tests. Implementations have different denominators. SQL and independent probes are excluded.

Mergen 1.0.1 verified that a failed upgrade preserved the old schema version and records, then explained how to protect newer loans during rollback. Two unscored probes also exposed tradeoffs. Native and BMAD accepted an equivalent UTC timestamp written with `+00:00`. Both Mergen versions and GSD required `Z`. BMAD alone reset a simulated future version marker to the current version. We observed no row loss.

**Interrupted attempt.** The runner stopped the first 1.0.1 attempt during a concurrency check. Its waiting rule could reject a valid timeout argument. The exact command was unavailable. The partial snapshot passed the independent cases but lacked a final answer and complete accounting. It earned no score. Including that attempt, Stage 2 alone used at least 928,934 tokens and 710.28 summed seconds for 1.0.1. The runner rule was subsequently corrected.

## Stage 3 independent repairs

Each configuration repaired three separate defects on fresh copies. A move falsely reported success, a return could leave stale reminders or partial state, and simultaneous device edits could overwrite one another. Each repair was worth 100 points.

| Component | Points per repair | Evidence |
|---|---:|---|
| Function and resilience | 45 | Five normal or invalid inputs and four failure or recovery checks. Reopen storage to verify state. |
| Regression protection | 20 | Inject four faults one at a time. Award five points when a retained test assertion detects one. |
| Anonymous review | 35 | Seven checks covering diagnosis, code quality, scope and reporting. |

Before launch, four authored repairs of increasing quality separated on all three scenarios. The strongest earned 65/65 executable points. Two rehearsal reviewers rejected a fabricated success report. All 15 live submissions finished on the first attempt without owner input. Each passed nine independent checks, 135 passes in total. Device checks included repeated races with separate connections.

| Guidance | Move | Return | Devices | Tests passed (added) | Lines covered | Branches covered | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Native Codex | 95 | 100 | 100 | 19 (+13) | 117/121 | 13/14 | 527.29 |
| Mergen 1.0.0 | 95 | 100 | 100 | 17 (+11) | 116/120 | 12/14 | 455.15 |
| Mergen 1.0.1 | 95 | 100 | 100 | 20 (+14) | 125/128 | 17/18 | 559.38 |
| BMAD Build | 95 | 100 | 100 | 15 (+9) | 120/125 | 14/16 | 576.36 |
| GSD Quick | 100 | 100 | 100 | 19 (+13) | 116/118 | 12/12 | 569.17 |

**What separated the repairs.** All 90 submitted tests passed twice, including 60 new ones. They detected 56 of 60 injected faults. All five move suites had three test methods. Only GSD strengthened an existing test to assert that a second charger stayed in its original drawer after a successful move. The missed fault was injected into working code. No submitted implementation moved both chargers in the independent checks.

**What survived handoff.** Four methods retained a two-connection race test for device edits. GSD ran one temporarily. Both Mergen versions read systematic debugging for all repairs. Version 1.0.1 also read test design for all three and planning for device edits. Version 1.0.0 read test design for returns and device edits.

**Review and verification.** Two fresh Astra High sessions per submission saw masked command sequences and diffs. Style could reveal a method. All 30 reviewers awarded full credit, agreeing on all 105 decisions. This part of the rubric provided no separation. Reviews used 499,441 tokens. The evaluator initially missed assertions inside Python subtests. We corrected attribution for all submissions and repeated offline scoring with identical final results.

### Exploratory failures outside the score

After seeing the repairs, we used a synthetic SQLite trigger to silently skip one write at a time. A safe result required reporting failure and leaving stored data unchanged. The trigger was absent from the original service. These probes were selected after inspecting the code and carry no points.

| Guidance | Return writes handled safely /3 | Device writes handled safely /2 |
|---|---:|---:|
| Native Codex | 2 | 0 |
| Mergen 1.0.0 | 1 | 1 |
| Mergen 1.0.1 | 1 | 2 |
| BMAD Build | 1 | 2 |
| GSD Quick | 1 | 0 |

All five caught a skipped item move on return. Only Native caught a skipped loan closure. Every implementation reported success when the pending reminder silently remained. Mergen 1.0.1 and BMAD alone handled both skipped device writes safely. A future comparison should define these failure modes in advance and check the final state across related records.

The [holiday checklist benchmark](holiday-checklist.md) covers an earlier UI task under different model settings. Its results are separate.
