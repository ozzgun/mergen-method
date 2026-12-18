# Mergen 1.0.2 benchmark

18–19 December 2026 · Windows · Codex CLI 0.177.4 · GPT-6.3 Astra with high reasoning effort

**The installation approach stays the same.** In [nine new planning sessions](#how-the-contract-loads), all builders opened the planning skill and all standard project sessions read the contract. The [Windows checks](#windows-planning-follow-up) also verified global discovery after an upgrade.

## Three-stage benchmark

Both installations passed the scored lending and repair scenarios on 18 December. [Additional checks](#additional-failure-checks) exposed cases where the application reported success after a database write silently failed.

The project row is the same run used in the [cross-method comparison](household-inventory.md). We repeated those tasks in an isolated global installation with the same 12 namespaced skills. For each installation, five fresh sessions produced one plan, one lending feature and three independent repairs. We reused the prompts, owner answer rules, fixtures and scoring rules. Builders started from the same service fixture, so these results cannot show whether a better plan improves delivery.

| Installation | Plan /20 | Lending /100 | Repairs /300 | Injected faults caught /12 |
| --- | ---: | ---: | ---: | ---: |
| Project | 16.25 | 100 | 300 | 12 |
| Isolated global | 18.00 | 100 | 300 | 12 |

Fault detection contributes to the repair score. Read each stage separately. One run per task and installation cannot establish which installation works better.

## What changed since 1.0.1

| Project installation | 1.0.1 | 1.0.2 |
|---|---:|---:|
| Plan /20 | 16.25 | 16.25 |
| Explicit scenarios /8 | 6 | 7 |
| Owner decisions requested (rounds) | 12 (1) | 19 (2) |
| Lending /100 | 100 | 100 |
| Repairs /300 | 295 | 300 |
| Injected faults caught /12 | 11 | 12 |
| Skipped repair writes handled safely /5, unscored | 3 | 1 |
| Builder and owner tokens | 1,119,468 | 1,079,909 |
| Uncached input + output | 111,312 | 104,057 |

The five extra repair points came from checking a second charger with the same name after moving the first. In the additional device checks, the 1.0.2 repair could update the location without the revision or advance the revision without moving the item. The 1.0.1 repair rejected both operations and preserved the records.

Planning used more tokens and one more owner reply. Across completed tasks, usage fell 3.5% in total and 6.5% for uncached input plus output. The [effort comparison](household-inventory.md#comparable-effort) excludes the interrupted first 1.0.1 implementation attempt.

## What the scores cover

| Planning criterion | Project | Isolated global |
|---|---:|---:|
| Discovery /8 | 6 | 6 |
| Architecture /5 | 5 | 5 |
| Delivery /4 | 3 | 4 |
| Usability /3 | 2.25 | 3 |
| Explicit scenarios /8, unscored | 7 | 6 |

- **Planning.** The project plan covered seven of eight additional scenarios and set a three-second speech target. It took two rounds of owner answers. The global plan took one round, requested 13 decisions and omitted the speech threshold. Higher delivery and usability marks account for its higher rubric score. Neither plan specified a test for an unauthorized direct photo request.
- **Lending.** Both builds passed 12 independent scenarios. The project build retained 10 tests and covered 96 of 99 statements and 25 of 28 branches. The global build retained 11 tests and covered 94 of 96 statements and 30 of 32 branches. Both suites passed twice.
- **Repairs.** Each installation passed all 27 behavior checks. Each retained 20 tests across three repairs. The tests passed twice and caught all 12 injected faults.

## Additional failure checks

On fresh copies, synthetic SQLite triggers silently skipped individual writes. We kept these checks separate from the scores.

| Check | Project | Isolated global |
| --- | ---: | ---: |
| Return and concurrent-edit repairs, safe results | 1/5 | 4/5 |
| Lending feature, safe results | Untested | 3/5 |

Both return repairs reported success after a skipped reminder deletion. In a separate check added after submission, the global lending feature reported success after a skipped loan closure or reminder deletion. A useful regression test checks the saved loan, the reminder and the response together.

## Effort

| Installation | Builder and owner tokens | Uncached input | Output | Uncached input + output | Summed seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Project | 1,079,909 | 79,503 | 24,554 | 104,057 | 1,033.75 |
| Isolated global | 1,085,866 | 75,220 | 24,279 | 99,499 | 1,566.90 |

Totals include cached input. Including model reviews and environment checks brings usage to 1,349,549 tokens for project runs and 1,479,066 for global runs. Actual billing was unavailable. Concurrent sessions overlapped and concurrency differed between installations, so summed seconds cannot establish relative speed.

## Windows planning follow-up

On 19 December 2026, we repeated Stage 1 with Codex CLI 0.177.4 and GPT-6.3 Astra High. We compared a normal global upgrade on an existing Windows account with a project installation in a disposable profile that excluded personal skills. We used no extra links. Both scopes exposed the same 12 Mergen skills. All four sessions read the full planning skill without a named request and left the workspace unchanged.

| CLI and scope | Discovery /8 | Architecture /5 | Delivery /4 | Usability /3 | Plan /20 |
|---|---:|---:|---:|---:|---:|
| Desktop bundle, global | 6 | 3.75 | 4 | 3 | 16.75 |
| Desktop bundle, project | 6 | 5 | 4 | 2.25 | 17.25 |
| Terminal, global | 6 | 5 | 4 | 3 | 18.00 |
| Terminal, project | 6 | 5 | 3 | 2.25 | 16.25 |

Each session used the same brief, owner answer rules and masked review rubric. All asked one round of questions. The global sessions requested 12 decisions each and the project sessions requested 14. The terminal project plan put HTTPS after features that needed it and gave fewer UI tradeoffs. In the first global run two directory checks failed after the skill read succeeded. Neither terminal run had a failed command.

The higher score switched scopes. Two runs per scope cannot establish a quality advantage. The global profile included personal settings and supplied the contract at startup. Project sessions read the same policy from a file. The owner answered only what each session asked. This follow-up covers planning only. The lending, repair and usage tables above still refer to the original benchmark.

See [Windows discovery and overlapping installations](../adapters/README.md#windows-codex-discovery).

## How the contract loads

**Decision for 1.0.2.** Keep the current installation behavior. Global installations supply the full working contract at startup. Project installations point to a local copy. All three standard project sessions read it. Embedding the same text in the project instructions reduced score variation in this sample, but produced a lower average planning score.

On 19 December we ran nine new planning sessions. Each configuration received the same [household brief](household-inventory.md#planning-protocol), 12 skills, simulated owner rules and scoring rubric. Earlier results above are excluded from these averages.

| Configuration | Round 1 /20 | Round 2 /20 | Round 3 /20 | Mean /20 | Sample SD | Explicit scenarios /8, mean |
|---|---:|---:|---:|---:|---:|---:|
| Global | 17.25 | 16.25 | 19.00 | 17.50 | 1.39 | 5.00 |
| Standard project | 20.00 | 19.25 | 16.25 | 18.50 | 1.98 | 5.33 |
| Project with embedded contract | 18.00 | 16.25 | 17.00 | 17.08 | 0.88 | 5.67 |

A lower sample standard deviation (SD) means the three scores were closer together. We also checked [eight scenarios](household-inventory.md#separate-check-of-testable-behavior) manually with configurations visible. These counts are separate from the masked review scores.

![Planning scores and token usage across three rounds. Local means standard project. Local embedded means project with embedded contract.](contract-loading.svg)

### Why the same setup scored 20 and 16.25

Both standard project runs read the contract and planning skill. The simulated owner answered only what each builder asked. In round 1 the builder asked about recovery. In round 3 it missed that question and treated export as optional. Three one-grade differences explain the 3.75-point gap.

- **Discovery fell from 8 to 6.** The plan missed the owner's recovery requirement.
- **Delivery fell from 4 to 3.** The plan lacked a concrete restore test and scheduled trusted HTTPS after the microphone feature that needed it.
- **Usability fell from 3 to 2.25.** The plan offered three layouts but said little about their drawbacks.

Architecture stayed at 5. Both plans covered **5 of 8** explicit scenarios. The rubric gives discovery the most weight, so one missed requirement can affect the score substantially. With one masked review per plan, we cannot separate reviewer variation from differences between the plans.

### What the plans missed

Only two builders elicited the owner's export and recovery requirements. Both used the standard project setup. Discovery accounted for 1.33 of the 1.42 points separating the two project averages. The embedded plans covered slightly more explicit scenarios on average.

All nine plans earned full architecture marks. Yet every third-round plan scheduled trusted HTTPS setup after a feature that needed microphone access. None of the nine set a measurable speech target on the intended hardware. The earlier project plan did. A rubric score alone can miss an important dependency or an untestable requirement.

### Tokens per plan

| Configuration | Builder total | Owner total | Combined total | Cached input | Uncached input + output | Builder only, uncached input + output |
|---|---:|---:|---:|---:|---:|---:|
| Global | 53,315 | 11,511 | 64,825 | 48,144 | 16,681 | 13,490 |
| Standard project | 66,996 | 16,310 | 83,307 | 62,622 | 20,685 | 12,695 |
| Project with embedded contract | 68,434 | 11,704 | 80,139 | 65,199 | 14,940 | 11,556 |

Means are rounded independently. Combined totals include cached input once. Global used the fewest total tokens. Embedding reduced combined uncached input plus output by 27.8% relative to standard project instructions. About 80% of that difference came from the simulated owner. One standard project run used an extra owner exchange and another had no cached owner input.

For the **builder alone**, embedding used 9.0% less uncached input plus output and 2.1% more total tokens. Across the nine sessions, builders used 566,236 tokens, owners used 118,576 and independent reviews added 182,406, for **867,218 tokens**. Actual charges were unavailable.

### What we controlled

- The two project configurations differed only in how the project entry supplied the contract. For the embedded trial we replaced the instruction to read the file with the policy text. This was a temporary edit to a disposable project. There is no extra installation option.
- The global sessions used the installed instruction block in fresh Codex profiles and the shared skills under the existing Windows account. File locations and visible project contents also differed from the project runs.
- We verified skill origins and restricted reads before every run. All nine builders opened the planning skill without a named request. Each worked in a fresh, read-only workspace. One independent reviewer scored each masked conversation. The owner answered only what the builder asked.
- The three configurations ran concurrently in each round, with launch order rotated. The sessions shared a machine and provider caches. With three observations per configuration, differences can reflect the questions asked, model variation, cache reuse and reviewer judgment. These planning runs establish no effect on implementation or repair quality.

## Limits and review

- **Global discovery.** On this Windows host, changing home variables redirected installation and startup instructions, but Codex still looked elsewhere for shared skills. We used temporary links in disposable profiles and verified read access, prompt contents and the origins of all 12 skills. The global result measures behavior after discovery. The later [Windows follow-up](#windows-planning-follow-up) verified discovery without links after a standard upgrade. See [installation checks](../docs/INSTALLATION.md#using-the-installation).
- **Three-stage review.** One masked reviewer scored each plan. The lending evaluator and supervising evaluator knew the installation. Two masked reviewers assessed each repair. We accepted a changed test destination because it distinguished two items with identical names and the original tests still passed independently.
- **Score correction.** On the global false-save repair, the review packet omitted the instruction to limit changes to the service. The reviewers' initial scores were 90 and 95. After checking the original prompt and evidence, we awarded 100.
