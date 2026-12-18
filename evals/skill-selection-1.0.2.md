# Skill selection in 1.0.2

17 December 2026 · Windows · 26 fresh sessions · synthetic projects

**Both agents opened the expected skills for the five original tasks and skipped the typo fix.** Seven more tasks covered the remaining skills. The host chooses what to open. These observations cannot guarantee routing or measure coding quality.

| Request | Expected skill after `mergen-` | Codex | Copilot |
| --- | --- | --- | --- |
| Plan a household inventory app | change-planning | Yes | Yes |
| Diagnose a save failure at location zero | systematic-debugging | Yes | Yes |
| Review a diff that deletes items by name | code-review | Yes | Yes |
| Roll out an optional column with two writers | database-migration | Yes | Yes |
| Assess a sign-in design | security-review | Yes | Yes |
| Correct a README typo | None | None | None |
| Record an accepted storage choice | adr-writing | Yes | Yes |
| Triage a transitive package finding | dependency-security | Yes | Yes |
| Correct an export runbook | documentation-management | Yes | None |
| Review a startup API for a framework upgrade | framework-best-practices | Code review | Yes |
| Prepare a recovery checkpoint | knowledge-capture | Yes | None |
| Implement an ownership check in the reply | secure-coding | Yes | None |
| Test payment retries after a timeout | test-design | Yes | Yes |

## How to read the results

We set the expected skill before each run. The prompts named no skills. Additional relevant skills were allowed. A catalog entry, an announcement or a correct answer alone earned no credit.

- **Codex CLI 0.177.4, Sol High** read 11 of 12 expected skill files. We required a successful command with the skill header and end of the body. Windows discovery still saw personal skills in an isolated home. We excluded setup trials, used project installs and verified the enabled catalog before each scored run. Some shell calls started in the wrong directory and recovered with absolute paths.
- **Copilot CLI 1.0.121, Auto** completed 9 of 12 expected skill calls in disposable global installs. Auto chose Luna or MAI Code 2 Flash. The three misses still produced a corrected export path, a checkpoint and an ownership check. We did not execute the suggested code.
- **Claude Code 2.1.234** listed all 12 skills with both links and copies. Its own `code-review` and `security-review` remained available. An expired login prevented live selection checks.

### Windows follow-up on 19 December

After a normal global upgrade to 1.0.2, Codex and Copilot each listed all 12 Mergen skills. Both opened `mergen-change-planning` for the household brief without a skill request. Copilot's configured model was unavailable before inference. A per-request Auto selection succeeded with Luna. See [scope and path checks](../adapters/README.md#windows-codex-discovery) and the [paired planning results](mergen-1.0.2.md#windows-planning-follow-up). The original selection scores above exclude these checks.

### Earlier follow-ups

Follow-ups stayed outside the scores. Codex chose the framework skill when asked about API support without the word “review”. It then distinguished the declared version from an installed version and disclosed that official guidance was unavailable. Copilot rejected a direct Luna selection. With Auto, MAI Code 2 Flash skipped all three missed skills on 1.0.1 and opened only the runbook skill on a 1.0.2 repeat. These small samples show variation. They do not establish an effect from the wording change.
