#!/usr/bin/env python3
"""Claude Code PostToolUse hook: tell the agent when an edit added em dashes.

Exit 2 shows stderr to the agent. The edit has already happened, so nothing is undone.
"""
import json
import sys

EM_DASH = "\u2014"


def added_em_dashes(event):
    tool_input = event.get("tool_input", {})
    response = event.get("tool_response")
    new_text = tool_input.get("new_string") or tool_input.get("content") or tool_input.get("new_source") or ""
    old_text = tool_input.get("old_string") or ""
    if "content" in tool_input and isinstance(response, dict):
        old_text = response.get("originalFile") or ""
    return new_text.count(EM_DASH) - old_text.count(EM_DASH)


def main():
    event = json.load(sys.stdin)
    added = added_em_dashes(event)
    if added > 0:
        tool_input = event["tool_input"]
        path = tool_input.get("file_path") or tool_input.get("notebook_path")
        print(
            f"The writing rule bans em dashes (U+2014). This edit added {added} to {path}. "
            "Replace each one with a comma, parentheses, a colon, a semicolon, or a new sentence. "
            "Leave it only when it is quoted text or data that must stay exact.",
            file=sys.stderr,
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
