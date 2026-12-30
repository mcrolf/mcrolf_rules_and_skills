# Rules and skills

The purpose of these rules and skills is to give agents the working habits of people who have built and operated serious systems. They bring together knowledge from enterprise architecture veterans, traditional finance experts, manufacturing software experts, and newer programmers who learned from seasoned veterans.

[`AGENTS.md`](AGENTS.md) is the source of truth. Each provider gets a short entry-point file that points at it. Do not copy the rule text into provider files.

This repository contains:

| Path | Role |
| --- | --- |
| `AGENTS.md` | Discovery, precedence, and where to read rules and skills |
| `rules/*.md` | Always-on rules: privacy and permissions, parallel delegation, writing, token efficiency, domain language, clean code, ongoing development. `rules/*.mdc` symlinks to the same file for Cursor |
| `skills/*/SKILL.md` | `clean-code`, `frontend-design`, `knowledge-bank`, `liquid-aqua-ui`, `project-inventory`, `pull-request`, `react-best-practices`, `tough-critic`, `web-security`. Each skill folder is standalone |
| `hooks/*.py` | A hook that loads these rules into Codex and Cursor, and Claude Code hooks that enforce two of the rules |
| `.githooks/pre-commit` | Stops a commit here when a skill's copy of a rule is out of date |
| `scripts/sync-skill-references.sh` | Copies rules and the clean-code and web-security skill folders into the skills that bundle them. `--check` reports stale copies |

`AGENTS.md` looks for `~/.agents/rules` and `~/.agents/skills`. A clone by itself is not enough.

Each skill carries copies of the rules and guides it uses in `references/`, so a skill folder works when installed on its own. The files in `rules/` and `skills/clean-code/` are the sources. After editing one, run `scripts/sync-skill-references.sh` and commit the updated copies. Open this repository in a provider you already use, paste the shared prompt, then paste the prompt for each provider you want.

## What's included

Here is a short summary of every rule and skill, so you can see what each one does without opening it. The [hooks](#hooks) have their own section below.

### Rules

A rule is always on. The agent applies every rule before it plans or starts a task.

| Rule | What it asks the agent to do |
| --- | --- |
| [`clean-code`](rules/clean-code.md) | Before writing, changing, or reviewing code, apply the `clean-code` skill. Use clear names, small focused functions, and the project's own conventions. Add abstraction only for a present need. |
| [`domain-language`](rules/domain-language.md) | Use the project's own names for things in code, UI, docs, and chat. Point out a term that does not match the codebase. Do not add a second name for something that already exists. |
| [`ongoing-development`](rules/ongoing-development.md) | Start each new feature on its own branch, never on `main`. When the work is done and its checks pass, commit and push. Ask before opening a pull request. |
| [`parallel-delegation`](rules/parallel-delegation.md) | Hand independent subtasks to subagents so they run at the same time without getting in the way of work in progress. Pick the model that fits each subtask, and keep expensive models off simple work. |
| [`privacy-and-permissions`](rules/privacy-and-permissions.md) | Leave permissions, secrets, and private data alone. Never spy on people, get around a block, or hide a mistake. Ask before risky steps such as using `sudo`, capturing the screen, uploading files, or deleting work. Mark warnings with `PRIVACY FLAG:`. |
| [`token-efficiency`](rules/token-efficiency.md) | Read, search, edit, and reply with less waste. Still finish the whole task, and never skip security, error handling, accessibility, or verification to save tokens. |
| [`writing`](rules/writing.md) | Write product copy from real facts, not marketing templates. Write guides and docs in plain words a newcomer can follow. Use no em dashes. |

### Skills

A skill is a set of instructions the agent loads when a task needs it, or when you name it, such as `/pull-request` in Claude Code.

| Skill | Use it to |
| --- | --- |
| [`clean-code`](skills/clean-code/SKILL.md) | Write, change, review, or refactor code. Covers names, functions, layout, errors, boundaries, modules, tests, concurrency, and code smells, with a deeper reference file for each. |
| [`frontend-design`](skills/frontend-design/SKILL.md) | Design, build, or review pages, components, and apps. Gives each product a look that fits it, and checks the work against WCAG 2.1 AA for accessibility. |
| [`knowledge-bank`](skills/knowledge-bank/SKILL.md) | Write a set of project docs from the code and any files you attach: architecture, user flows, features, a domain glossary, data models, and other key facts. |
| [`liquid-aqua-ui`](skills/liquid-aqua-ui/SKILL.md) | Style a web app with Liquid Aqua: Apple's Liquid Glass for navigation and controls, plus the blue gel, gloss, and pinstripes of Mac OS X Aqua. Comes with CSS, a refraction component for React or plain JavaScript, accessibility fallbacks, and steps to check the result. |
| [`project-inventory`](skills/project-inventory/SKILL.md) | Keep an HTML and PDF report of your projects, with their GitHub repos, server resources, and other notes. The first time, it asks which folder holds your projects and where to save the report, then remembers. |
| [`pull-request`](skills/pull-request/SKILL.md) | Write a pull request title and description. It names what changed, the problems fixed, each new feature, the testing done, and how risky the merge is. |
| [`react-best-practices`](skills/react-best-practices/SKILL.md) | Read or write React components. Covers hooks, effects, refs, state, lists, and component design, including when not to use an effect. |
| [`tough-critic`](skills/tough-critic/SKILL.md) | Review a whole codebase against `clean-code` and `domain-language`, plus `web-security` if you ask. Writes an HTML or PDF report of problems and suggested fixes. It does not change the code unless you ask. |
| [`web-security`](skills/web-security/SKILL.md) | Build or review web apps and APIs safely. Covers threat modeling, injection, XSS, sign-in, sessions, access control, files, secrets, dependencies, server hardening, LLM features, and security testing, mapped to OWASP Top 10:2025 and ASVS 5.0. |

## One rule, no AGENTS.md

Copy or link that rule's `.md` file into the directory the harness already loads. The file is the rule. `description` and `alwaysApply` are Cursor fields on top of the markdown.

- Claude reads `.md` in `.claude/rules/` and `~/.claude/rules/`. These rules set no `paths`, so Claude loads them every session and ignores the Cursor fields.
- Cursor's project and user rule loader reads `.mdc` in `.cursor/rules/` and `~/.cursor/rules/`. Link `rules/<name>.mdc`. That name points at the `.md` file. Saving a copy into `.cursor/rules/` means saving the `.md` contents under the `.mdc` name.
- A harness that collects `*.md` from a rules directory can take the `.md` file as-is.

Codex loads instructions from `AGENTS.md`. Name this rule from an `AGENTS.md` that session already reads, or paste the rule there.

## Prompt your agents to handle this for you
Follow the instructions below to get your agents to handle setup and configuration for you.

## Shared install

Paste this once:

```text
Install the rules and skills in this repository as my personal agent setup.

Link this repo into ~/.agents. Do not copy file contents.

- Link AGENTS.md to ~/.agents/AGENTS.md.
- Link each rules/*.md file into ~/.agents/rules/. Leave the .mdc symlinks out of that directory so the same rule is not applied twice.
- Link each directory in skills/ into ~/.agents/skills/, keeping the directory name.

If a destination is already a real directory, leave it in place and tell me so I can move it aside. Leave any other skills already in ~/.agents/skills alone.

When you finish, show me the links you created.
```

The provider prompts below assume this install is done.

## Codex

Codex loads global instructions from `~/.codex/AGENTS.md` and user skills from `~/.agents/skills`. It cannot import other files, so a hook reads `~/.agents/AGENTS.md` and every rule when a session starts. Edits to those files reach the next session on their own. Paste this in Codex:

```text
Make Codex load my shared agent instructions at the start of every session.

- Copy hooks/load-shared-rules.py to ~/.agents/hooks/load-shared-rules.py. Use a copy so the hook keeps working when this repository changes branches.
- In ~/.codex/hooks.json, add a SessionStart hook and a SubagentStart hook. Each one is a command hook that runs "/usr/bin/python3 \"$HOME/.agents/hooks/load-shared-rules.py\" codex" with "timeout": 15 and "additionalContextLimit": 20000. Keep any hooks already there.
- At the top of ~/.codex/AGENTS.md, add a short note: if the text "Shared agent rules loaded" is not in context, read and follow ~/.agents/AGENTS.md before starting any task, and report it if that file cannot be read. Keep the rest of the file.
- Do not install these skills under ~/.codex/skills. Codex already reads ~/.agents/skills, and a second copy would list each skill twice.
- Do not replace a repository AGENTS.md. That file is for the project, and Codex loads it in addition to ~/.codex/AGENTS.md.

When you finish, tell me to run codex in a terminal, type /hooks, and trust both new hooks. Codex skips hooks until I trust them.
```

## Claude

Claude Code reads `CLAUDE.md`, not `AGENTS.md`. It loads skills from `~/.claude/skills`, not from `~/.agents/skills`. Paste this in Claude Code:

```text
Load my shared agent instructions and the skills in this repository for every Claude Code project.

Write ~/.claude/CLAUDE.md so it imports ~/.agents/AGENTS.md with @~/.agents/AGENTS.md and nothing else. Do not copy the rule text. Do not also link these rules into ~/.claude/rules while that import is in place, or Claude loads each rule twice.

Link each skill directory from this repo into ~/.claude/skills/, keeping the directory name. Claude names a skill after its directory. If a destination is already a real directory, leave it and tell me. If this Claude instance uses CLAUDE_CONFIG_DIR, use that directory instead of ~/.claude.

When you finish, tell me to start a new session and run /context, and to expect CLAUDE.md under Memory files. Remind me that an explicit skill mention expands one skill per message: /clean-code, /frontend-design, /knowledge-bank, /liquid-aqua-ui, /project-inventory, /pull-request, /react-best-practices, /tough-critic, or /web-security.
```

## Cursor

T3 Code calls this provider Grok Build. Cursor loads user skills from `~/.agents/skills` and `~/.claude/skills`. It does not load `~/.agents/AGENTS.md` or `~/.cursor/rules/` in every session, so a hook reads the rules for it. Paste this in Cursor:

```text
Make Cursor load my shared agent instructions in every session.

- Copy hooks/load-shared-rules.py to ~/.agents/hooks/load-shared-rules.py. Use a copy so the hook keeps working when this repository changes branches.
- In ~/.cursor/hooks.json, set "version" to 1 and add a sessionStart hook that runs "/usr/bin/python3 \"$HOME/.agents/hooks/load-shared-rules.py\" cursor" with "timeout": 15. Keep any hooks already there.
- Check that each skill in ~/.agents/skills is available. If ~/.cursor/skills has a different skill with the same name, tell me. Do not delete it.

When you finish, tell me to quit and reopen Cursor or T3 Code once. A workspace that was already open keeps its old hook settings until then.
```

The hook and `~/.agents/skills` stay on this machine. Cursor does not copy them to Cloud Agents, Agents Window remote SSH, or self-hosted workers. To use the same skills there, paste this as well:

```text
Link the skills from this repository into ~/.cursor/skills so I can sync them for Cloud Agents. Skip any destination that is already a real directory, and tell me which ones you skipped. Then tell me to turn on Settings → Agents → Sync Skills for Cloud Agents. Only ~/.cursor/skills syncs, and the synced skills stay private to me.
```

## Hooks

A hook is a small script that runs by itself at a set moment. `load-shared-rules.py` is covered in the Codex and Cursor sections. The two hooks below work in Claude Code only.

| Script | When it runs | What it does |
| --- | --- | --- |
| `protect-default-branch.py` | Before Claude edits a file or runs a shell command | Blocks file edits, `git commit`, and `git push` on the default branch, such as `main` |
| `flag-em-dashes.py` | After Claude edits a file | Tells Claude to replace any em dashes it just added |

The first hook skips files Git ignores and new repositories with no commits. It cannot see every case. A shell command that writes a file on `main` still works, and so does Git run inside another script.

To turn the hooks on, paste this in Claude Code:

```text
Turn on the hooks from this repository for every Claude Code project.

- Link hooks/protect-default-branch.py and hooks/flag-em-dashes.py into ~/.agents/hooks/.
- In ~/.claude/settings.json, add a PreToolUse hook with the matcher "Edit|Write|NotebookEdit|Bash" that runs "$HOME/.agents/hooks/protect-default-branch.py".
- In the same file, add a PostToolUse hook with the matcher "Edit|Write|NotebookEdit" that runs "$HOME/.agents/hooks/flag-em-dashes.py".
- Keep every other setting. Run the scripts directly, not through python3. Python exits with code 2 when a script is missing, and Claude Code reads code 2 as "block".
```

To turn on the commit check in your clone, run this once:

```bash
git config core.hooksPath .githooks
```

To test all the hooks, run `python3 hooks/test_hooks.py`. You should see `OK` on the last line.

## T3 Code

T3 Code does not keep its own rules or skills. It runs Codex, Claude Code, or Cursor (shown as Grok Build), and it lists whatever that provider already loads. In a T3 session, paste the shared prompt if you have not yet, then paste the prompt for the provider that session is using. If that Claude instance has a custom `CLAUDE_CONFIG_DIR`, say so in the Claude prompt.

After the agent finishes, tell T3 to pick up the new files:

```text
The provider files for this session are in place. Tell me the T3 steps to load them: Restart agent session from the command palette, then check the skill list with $. If a skill is still missing, say to refresh that provider under Settings → Providers.
```

Home-directory files still apply in T3 worktrees under `~/.t3/worktrees/<project>/`. A project `AGENTS.md` or `CLAUDE.md` applies when it is in the checkout T3 is using.
