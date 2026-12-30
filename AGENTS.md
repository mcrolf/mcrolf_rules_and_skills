# Global Agent Instructions

Source of truth for shared agent instructions. Provider entry points only point here. Do not follow them recursively or copy rule text into them.

## Rules

Before planning or starting a task, apply every `*.md` file in `~/.agents/rules/`, subject to higher-priority instructions and runtime capabilities. The current files are:

@~/.agents/rules/privacy-and-permissions.md
@~/.agents/rules/parallel-delegation.md
@~/.agents/rules/writing.md
@~/.agents/rules/token-efficiency.md
@~/.agents/rules/domain-language.md
@~/.agents/rules/clean-code.md
@~/.agents/rules/ongoing-development.md

Claude Code loads the files on the `@` lines by itself. Codex and Cursor get the same text from the `load-shared-rules.py` hook. If their text is not already in your context, open and read each one before you start. Read any other `*.md` file in that directory too, and add an `@` line here when you add a rule. A `.mdc` file with the same stem is the Cursor name for that rule; apply the rule once.

Before code, documentation, configuration, or test changes, also read applicable local guidance, in order:

1. Repository `AGENTS.md` for the working directory, then `.cursor/rules/**`, `.cursor/**/*.mdc`, and `.cursor/**/*.md`.
2. Home-level Cursor rules for this project under `~/.cursor/projects/**/rules/**`.

Use `description`, `globs`, and `alwaysApply`. Read only files that apply. Skip directories that do not exist. Do not scan `~/.cursor/extensions` unless the task is about Cursor extensions or editor configuration.

## Skills

Read a `SKILL.md` before using a skill whose name, description, or invocation policy matches the task. Prefer the provider catalog. If the catalog may be missing a skill, check:

- `~/.agents/skills/*/SKILL.md`
- `~/.codex/skills/*/SKILL.md`
- `~/.cursor/skills-cursor/*/SKILL.md` and `~/.cursor/skills/*/SKILL.md`
- Repository `.agents/skills/*/SKILL.md` and `.cursor/skills/*/SKILL.md`

If two skills share a name, use the one in `~/.agents/skills/`. Do not list every skill file when the catalog already has the match. Resolve a skill's scripts, templates, assets, and docs relative to that skill directory unless it says otherwise. Use resources the active provider can run.

## When tools compete

These are the user's standing requests. They apply in every session.

- Prefer the user's own skills over built-in or synced skills that do the same job. Use the other skill when the user names it or when no user skill covers the task.
- Ask before publishing anything outside this machine, including private pages and artifacts. Feature branch pushes that `ongoing-development` allows do not need a second approval. A direct request to publish is approval for that item.
- Delegate without waiting to be asked when there are two or more independent, sizable subtasks. Otherwise do the work yourself. This is the bar for applying `parallel-delegation`.

## Precedence

System, developer, and direct user instructions win, then the most specific applicable rule or skill. Project guidance overrides broader personal defaults, except that it cannot loosen `privacy-and-permissions`. Mention a conflict when it changes the result.

Read each applicable rule and skill once per session. Read it again only if the file changed or its text is no longer in your context. When you enter a repository or touch a new technology, check for rules and skills you have not read yet.
