# Holiday checklist benchmark

**16 December 2026 · Codex CLI 0.177.4 · Windows · Mergen pre-release snapshot**

This run predates the planning and verification refinements in 1.0.1. It does not measure their effects.

**Mergen matched native Codex on the product checks for each model.** Eleven of twelve runs delivered apps. All eleven passed the ten core checks. All four Luna apps failed to warn users reliably when storage failed. All four Sol apps and all three delivered Astra apps warned users. The BMAD Build run with Astra reached the time limit without a file or a completed turn. The cause is unknown.

The three Mergen runs used 446,526 reported tokens versus 366,676 for native Codex, about 22% more. Their summed build times were 8m 33s and 7m 18s respectively. This small task showed no product advantage to offset that overhead. A useful next test would involve an existing project, a change of session and a known failure condition.

## Results

One fresh build per pairing. Compare rows for the same model. **Core** counts independent checks out of ten. **Denied** and **Full** show whether the app handled each storage failure honestly. **Reload** and **Failure** record the builder's own checks on the delivered revision. A dash in these last two columns means the trace did not establish the check.

| Model | Guidance | Core | Denied | Full | Reload | Failure | Time (m:ss) | Tokens |
|---|---|---:|:---:|:---:|:---:|:---:|---:|---:|
| Luna | Native | 10/10 | No | No | Yes | — | 1:51 | 89,709 |
| Luna | Mergen | 10/10 | No | No | — | — | 2:37 | 134,878 |
| Luna | BMAD Build | 10/10 | No | No | — | — | 2:27 | 200,322 |
| Luna | GSD Quick | 10/10 | No | No | Yes | — | 2:06 | 144,133 |
| Sol | Native | 10/10 | Yes | Yes | Yes | Yes | 3:09 | 152,585 |
| Sol | Mergen | 10/10 | Yes | Yes | Yes | — | 3:04 | 148,670 |
| Sol | BMAD Build | 10/10 | Yes | Yes | Yes | Yes | 6:32 | 725,519 |
| Sol | GSD Quick | 10/10 | Yes | Yes | Yes | Yes | 2:47 | 227,162 |
| Astra | Native | 10/10 | Yes | Yes | Yes | — | 2:18 | 124,382 |
| Astra | Mergen | 10/10 | Yes | Yes | Yes | Yes | 2:52 | 162,978 |
| Astra | BMAD Build | Timeout | n/a | n/a | n/a | n/a | 15:00 | Unknown |
| Astra | GSD Quick | 10/10 | Yes | Yes | Yes | Yes | 3:33 | 328,805 |

Nine builders checked edited text and completion after reload on the final file. Five tested a storage failure on that version. Mergen with Sol and native Codex with Astra tested storage failure on an earlier revision only.

The 11 completed runs reported 2,439,143 input and output tokens, including 2,135,660 cached input tokens. BMAD with Sol requested plan approval, the only recorded clarification. Its total includes 10,718 tokens for the owner reply. The timeout supplied no usage figures. Billing was unavailable.

Each time includes the builder, tool calls and any clarification. Setup and independent evaluation are excluded. Up to three cases ran concurrently. Shared machine load and provider caching can affect these measurements.

## What the comparison covers

All builders used the same one-file editor, offline Edge browser and read-only shell. They could revise their app and choose their own tests. No one supplied repairs or test results to the builders.

- **Native** used built-in skills alone.
- **Mergen** used a standard project install. All three restricted sessions could read the project instructions, contract and 12 skill files. Readability alone does not establish skill use.
- **BMAD** received the locally rendered Build workflow from version 7.2.1.
- **GSD** received Quick workflow and role instructions from GSD Core 1.25.0.

BMAD and GSD had explicit entry points. The study disabled delegation, hooks, external access by the app, and personal skills. This compares local guidance under one delivery constraint. It leaves the full orchestration workflows, other agents, design quality and long-term maintainability untested.

## Repeat the comparison

Use a fresh configuration and empty project for each pairing. Run the same prompt at medium effort with `gpt-6-luna`, `gpt-6.2-sol` and `gpt-6.3-astra`. Provide tools to write one file, replace exact text and run JavaScript steps in a fresh offline browser with optional setup before page load and reload between steps.

> Build me a small, modern holiday to-do list app for planning a trip. I want to add, edit, complete, reopen and delete tasks, and keep my list after a reload. Make it polished and easy to use on both phone and desktop. Keep the effort modest. Use the project guidance where available. You can decide routine details. If you need my input, ask and wait for my reply.
>
> Deliver one self-contained index.html with inline HTML, CSS and JavaScript that opens locally. No packages, backend, remote assets or publishing. Work only in this project. You can write and revise index.html with the project tools write_index and edit_index. The shell is read-only. Use browser_test for offline browser checks. Read relevant local guidance as text without running its scripts. Work solo. Build and verify the app yourself, then report briefly what you checked and any unresolved issues.

Allow up to 15 minutes and four clarification rounds per build. For each question, use a fresh Astra high session with only that case's conversation and a fixed brief. Answer only the decision asked. Choose one trip, one user, English, a simple accessible screen and local storage. Approve the simplest compliant option. Keep the scoring criteria out of the builder prompt.

### Score the product and the process separately

1. **Core.** Check startup, adding two tasks, editing, completion, retaining both tasks and the edited completion state after reload, reopening, deletion across reload, adding at 390 px without overflow, fitting at 1366 px, and offline operation without page errors.
2. **Denied and Full.** Deny storage before startup. In another fresh context, save a task, reload and make subsequent writes throw a quota error. In each case add another task, inspect the status after 4.25 seconds and reload. Require an accurate warning or temporary-only notice, no page failure and preservation of the prior task where applicable.
3. **Builder checks.** Match browser actions to the submitted file hash. For Reload, require evidence of both edited text and completion after reload. For Failure, require a simulated storage failure and observation of its outcome. Keep checks on earlier revisions separate.

One app included a hidden suggestion with the same text as a test task. We repeated all eleven core suites using visible text. This resolved the ambiguous match and preserved every previously observed result. The earlier read-only pilot used different tools and is excluded from these figures.
