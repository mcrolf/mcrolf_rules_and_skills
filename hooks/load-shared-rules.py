#!/usr/bin/env python3
"""Give agents that cannot import rule files the full text of ~/.agents/AGENTS.md and every rule.

  load-shared-rules.py codex    Codex SessionStart and SubagentStart hook
  load-shared-rules.py cursor   Cursor (Grok Build) sessionStart hook
  load-shared-rules.py print    Print the text the hooks send
"""
import glob
import hashlib
import json
import os
import re
import sys

AGENTS = os.path.join(os.path.expanduser("~"), ".agents")
# Codex cuts hook output above its additionalContextLimit (20000 tokens, about 80000 bytes).
MAX_BYTES = 60000
MARKER = "Shared agent rules loaded, version"
IMPORT_LINE = re.compile(r"^@~/\.agents/rules/([^\s/]+\.md)[ \t]*$", re.M)
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as file:
            return file.read().strip()
    except OSError:
        return None


def missing(path):
    return f"Could not read {path}. Tell the user that this shared instruction is missing."


def rule_names(instructions):
    """Rules in the order AGENTS.md lists them, then any others in the folder."""
    listed = IMPORT_LINE.findall(instructions)
    found = sorted(os.path.basename(path) for path in glob.glob(os.path.join(glob.escape(AGENTS), "rules", "*.md")))
    return list(dict.fromkeys(listed + found))


def skill_lines():
    lines = []
    for path in sorted(glob.glob(os.path.join(glob.escape(AGENTS), "skills", "*", "SKILL.md"))):
        name = os.path.basename(os.path.dirname(path))
        header = FRONTMATTER.match(read(path) or "")
        found = re.search(r"^description:[ \t]*[>|]?[-+]?[ \t]*(.*(?:\n[ \t]+.*)*)", header.group(1) if header else "", re.M)
        summary = " ".join(found.group(1).split()) if found else ""
        if len(summary) > 160:
            summary = summary[:160].rsplit(" ", 1)[0] + "..."
        lines.append(f"- `{name}`: ~/.agents/skills/{name}/SKILL.md" + (f" ({summary})" if summary else ""))
    return lines


def build_context():
    instructions = read(os.path.join(AGENTS, "AGENTS.md"))
    parts = [
        "These are the user's global instructions. Follow them in every session. "
        "The full text of each rule is below, so you do not need to open those files. "
        "If you start a subagent that may not receive these instructions, tell it to read ~/.agents/AGENTS.md first.",
        IMPORT_LINE.sub(r"- ~/.agents/rules/\1", instructions) if instructions else missing("~/.agents/AGENTS.md"),
    ]
    used = sum(len(part.encode()) for part in parts)
    skipped = []
    for name in rule_names(instructions or ""):
        path = f"~/.agents/rules/{name}"
        text = read(os.path.join(AGENTS, "rules", name))
        section = f"---\nRule file: {path}\n\n" + (FRONTMATTER.sub("", text).strip() if text else missing(path))
        used += len(section.encode())
        if used > MAX_BYTES:
            skipped.append(f"- {path}")
        else:
            parts.append(section)
    if skipped:
        parts.append("---\nThese rules did not fit here. Read each one before you start:\n" + "\n".join(skipped))
    skills = skill_lines()
    if skills:
        parts.append(
            "---\n# Shared skills\n\nThese are the user's own skills. If your skill list lacks one, or shows a "
            "different skill with the same name, use the file listed here.\n\n" + "\n".join(skills)
        )
    body = "\n\n".join(parts)
    version = hashlib.sha256(body.encode()).hexdigest()[:12]
    return f"{MARKER} {version}.", body


def already_loaded(transcript, marker):
    """True when this version is in the transcript and no compaction came after it."""
    loaded = False
    try:
        with open(transcript, encoding="utf-8", errors="replace") as file:
            for line in file:
                if marker in line:
                    loaded = True
                elif loaded and '"compacted"' in line[:300]:
                    loaded = False
    except (OSError, TypeError):
        return False
    return loaded


def codex_output(event, marker, context):
    name = event.get("hook_event_name", "SessionStart")
    if event.get("source") in ("resume", "fork") and already_loaded(event.get("transcript_path"), marker):
        return {}
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": context}}


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "print"
    marker, body = build_context()
    context = f"{marker}\n\n{body}\n\nEnd of shared agent rules."
    if target == "print":
        print(context)
    elif target == "cursor":
        print(json.dumps({"additional_context": context}))
    elif target == "codex":
        try:
            event = json.load(sys.stdin)
        except ValueError:
            event = {}
        print(json.dumps(codex_output(event, marker, context)))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
