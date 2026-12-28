# Rules and skills

The purpose of these rules and skills is to give agents the working habits of people who have built and operated serious systems. They bring together knowledge from enterprise architecture veterans, traditional finance experts, manufacturing software experts, and newer programmers who learned from seasoned veterans.

[`AGENTS.md`](AGENTS.md) is the source of truth. Each provider gets a short entry-point file that points at it. Do not copy the rule text into provider files.

This repository contains:

| Path | Role |
| --- | --- |
| `AGENTS.md` | Discovery, precedence, and where to read rules and skills |
| `rules/*.md` | Always-on rules: parallel delegation, writing, token efficiency, domain language, clean code, ongoing development. `rules/*.mdc` symlinks to the same file for Cursor |
| `skills/*/SKILL.md` | `clean-code`, `frontend-design`, `knowledge-bank`, `liquid-aqua-ui`, `project-inventory`, `pull-request`, `react-best-practices`, `tough-critic`, `web-security`. Each skill folder is standalone |
| `hooks/*.py` | Claude Code hooks that enforce two of the rules |
| `.githooks/pre-commit` | Stops a commit here when a skill's copy of a rule is out of date |
| `scripts/sync-skill-references.sh` | Copies rules and the clean-code and web-security skill folders into the skills that bundle them. `--check` reports stale copies |

`AGENTS.md` looks for `~/.agents/rules` and `~/.agents/skills`. A clone by itself is not enough.

Each skill carries copies of the rules and guides it uses in `references/`, so a skill folder works when installed on its own. The files in `rules/` and `skills/clean-code/` are the sources. After editing one, run `scripts/sync-skill-references.sh` and commit the updated copies. Open this repository in a provider you already use, paste the shared prompt, then paste the prompt for each provider you want.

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

Codex loads global instructions from `~/.codex/AGENTS.md` and user skills from `~/.agents/skills`. Paste this in Codex:

```text
Point Codex at my shared agent instructions.

Write ~/.codex/AGENTS.md as a short pointer. It should tell Codex to read and follow ~/.agents/AGENTS.md before starting any task, treat that file as the source of truth for rules and skills, and report it if the file cannot be read. Do not paste the rule text into ~/.codex/AGENTS.md.

Do not install these skills under ~/.codex/skills. Codex already reads ~/.agents/skills, and a second copy would list each skill twice.

Do not replace a repository AGENTS.md. That file is for the project, and Codex loads it in addition to ~/.codex/AGENTS.md.

When you finish, tell me how to confirm the skills clean-code, frontend-design, knowledge-bank, liquid-aqua-ui, project-inventory, pull-request, react-best-practices, tough-critic, and web-security are available. If a new skill does not appear, tell me to restart Codex.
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

Cursor loads user skills from `~/.agents/skills` on this machine. It does not load `~/.agents/AGENTS.md` outside the project that contains it. Paste this in Cursor:

```text
Make Cursor follow my shared agent instructions in every project, and confirm the skills from this repository are visible.

Check that clean-code, frontend-design, knowledge-bank, liquid-aqua-ui, project-inventory, pull-request, react-best-practices, tough-critic, and web-security resolve from ~/.agents/skills. Do not copy them unless one is missing.

Cursor does not load ~/.agents/AGENTS.md globally. Add this User Rule in Customize, under Rules:

Before starting any task, read and follow ~/.agents/AGENTS.md. It is the source of truth for shared global instructions, rule and skill discovery, precedence, and supporting resources. If it cannot be read, report the missing source of truth instead of silently proceeding without it.

If you cannot edit User Rules yourself, show me that text and tell me to paste it under Customize → Rules → User Rules. Do not inline the rule files into that text. The rule tells Agent to read the file.

Do not link these rules into a project's .cursor/rules unless I ask for that project. The .mdc names are symlinks to the .md rules, with alwaysApply set, and Cursor loads those names from .cursor/rules. The User Rule is what covers every project.

When you finish, tell me to confirm the eight skills under Customize → Skills.
```

`~/.agents/skills` stays on this machine. Cursor does not copy it to Cloud Agents, Agents Window remote SSH, or self-hosted workers. To use the same skills there, paste this as well:

```text
Link the skills from this repository into ~/.cursor/skills so I can sync them for Cloud Agents. Skip any destination that is already a real directory, and tell me which ones you skipped. Then tell me to turn on Settings → Agents → Sync Skills for Cloud Agents. Only ~/.cursor/skills syncs, and the synced skills stay private to me.
```

## Hooks

A hook is a small script that runs by itself at a set moment. These hooks work in Claude Code only.

| Script | When it runs | What it does |
| --- | --- | --- |
| `protect-default-branch.py` | Before Claude edits a file or runs a shell command | Blocks file edits, `git commit`, and `git push` on the default branch, such as `main` |
| `flag-em-dashes.py` | After Claude edits a file | Tells Claude to replace any em dashes it just added |

The first hook skips files Git ignores and new repositories with no commits. It cannot see every case. A shell command that writes a file on `main` still works, and so does Git run inside another script.

To turn the hooks on, paste this in Claude Code:

```text
Turn on the hooks from this repository for every Claude Code project.

- Link each script in hooks/, except test_hooks.py, into ~/.agents/hooks/.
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

T3 Code does not keep its own rules or skills. It runs Codex, Claude Code, or Cursor, and it lists whatever that provider already loads. In a T3 session, paste the shared prompt if you have not yet, then paste the prompt for the provider that session is using. If that Claude instance has a custom `CLAUDE_CONFIG_DIR`, say so in the Claude prompt.

After the agent finishes, tell T3 to pick up the new files:

```text
The provider files for this session are in place. Tell me the T3 steps to load them: Restart agent session from the command palette, then check the skill list with $. If a skill is still missing, say to refresh that provider under Settings → Providers.
```

Home-directory files still apply in T3 worktrees under `~/.t3/worktrees/<project>/`. A project `AGENTS.md` or `CLAUDE.md` applies when it is in the checkout T3 is using.
