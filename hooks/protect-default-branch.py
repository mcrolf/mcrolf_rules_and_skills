#!/usr/bin/env python3
"""Claude Code PreToolUse hook: block file edits, commits, and pushes on a repository's default branch.

Exit 2 blocks the tool call and shows stderr to the agent. This is a guardrail, not a security
boundary: a shell command it cannot read is allowed.
"""
import json
import os
import re
import shlex
import subprocess
import sys

SEPARATORS = ";&|()\n"
COMMAND_PREFIXES = {"if", "then", "elif", "else", "while", "until", "do", "!", "{", "time", "command", "exec", "sudo", "env"}
GIT_OPTIONS_WITH_VALUE = {"-c", "--git-dir", "--work-tree", "--namespace"}
PUSH_OPTIONS_WITH_VALUE = {"-o", "--push-option", "--receive-pack", "--exec"}
NEW_BRANCH_OPTIONS = {"-b", "-B", "-c", "-C", "--create", "--force-create", "--orphan"}


def git(directory, *args):
    """Return git's output, or None when the command fails."""
    result = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def current_branch(directory):
    """Return the checked-out branch, or None outside a repository, before the first commit, or when detached."""
    if git(directory, "rev-parse", "--verify", "-q", "HEAD") is None:
        return None
    return git(directory, "symbolic-ref", "--short", "-q", "HEAD")


def is_default_branch(directory, branch):
    origin_head = git(directory, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD")
    if origin_head:
        return branch == origin_head.split("/", 1)[1]
    return branch in ("main", "master")


def edit_problem(file_path, cwd):
    path = os.path.realpath(os.path.join(cwd, os.path.expanduser(file_path)))
    directory = os.path.dirname(path)
    while not os.path.isdir(directory):
        directory = os.path.dirname(directory)
    if git(directory, "rev-parse", "--is-inside-work-tree") != "true":
        return None
    branch = current_branch(directory)
    if not branch or not is_default_branch(directory, branch):
        return None
    if git(directory, "check-ignore", "-q", path) is not None:
        return None
    return f"{path} is in a repository that is on its default branch, `{branch}`."


def simple_commands(command):
    """Split a shell command line into word lists, one per simple command."""
    command = re.sub(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*)\n.*?^\s*\3$", r"\1", command, flags=re.S | re.M)
    command = command.replace("\\\n", " ")
    command = re.sub(r"^\s*#[^\n]*", "", command, flags=re.M)
    command = re.sub(r"\d*>&\d", " ", command).replace("&>", " >")
    lexer = shlex.shlex(command, posix=True, punctuation_chars=SEPARATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    words = []
    for token in lexer:
        if token and all(char in SEPARATORS for char in token):
            yield words
            words = []
        else:
            words.append(token)
    yield words


def without_redirects(words):
    kept = []
    skip_next = False
    for word in words:
        if skip_next:
            skip_next = False
        elif re.fullmatch(r"\d*(>>?|<)", word):
            skip_next = True
        elif not re.match(r"\d*[<>]", word):
            kept.append(word)
    return kept


def without_prefixes(words):
    index = 0
    while index < len(words) and (words[index] in COMMAND_PREFIXES or re.match(r"\w+=", words[index])):
        index += 1
    return words[index:]


def resolve_directory(path, base):
    """Return the directory a `cd` or `git -C` leads to, or None when it cannot be known."""
    if base is None:
        return None
    expanded = os.path.expandvars(os.path.expanduser(path))
    target = os.path.join(base, expanded)
    return target if os.path.isdir(target) else None


def split_git_options(words, cwd):
    """Return (directory, subcommand, arguments) for the words after `git`."""
    index = 0
    while index < len(words) and words[index].startswith("-"):
        if words[index] == "-C" and index + 1 < len(words):
            cwd = resolve_directory(words[index + 1], cwd)
            index += 2
        else:
            index += 2 if words[index] in GIT_OPTIONS_WITH_VALUE else 1
    return cwd, (words[index] if index < len(words) else ""), words[index + 1:]


def branch_after_switch(directory, arguments):
    """Return the branch that `git switch` or `git checkout` moves to, or None when it stays put."""
    for option, value in zip(arguments, arguments[1:]):
        if option in NEW_BRANCH_OPTIONS:
            return value
    names = [word for word in arguments if not word.startswith("-")]
    if "--" in arguments or len(names) != 1:
        return None
    is_branch = git(directory, "rev-parse", "--verify", "-q", f"refs/heads/{names[0]}") is not None
    return names[0] if is_branch else None


def pushed_branches(arguments, branch):
    """Return the remote branch names a `git push` would update."""
    positional = []
    skip_next = False
    for word in arguments:
        if skip_next:
            skip_next = False
        elif word in PUSH_OPTIONS_WITH_VALUE:
            skip_next = True
        elif not word.startswith("-"):
            positional.append(word)
    refspecs = positional[1:]
    if not refspecs:
        return [] if "--tags" in arguments else [branch]
    targets = [refspec.lstrip("+").split(":")[-1] for refspec in refspecs]
    return [branch if target in ("HEAD", "@") else re.sub(r"^refs/heads/", "", target) for target in targets]


def git_problem(directory, subcommand, arguments, branch):
    if "--dry-run" in arguments:
        return None
    if subcommand == "commit" and is_default_branch(directory, branch):
        return f"This would commit on the default branch, `{branch}`."
    if subcommand == "push":
        if "--all" in arguments or "--mirror" in arguments:
            return "This push includes the default branch."
        for target in pushed_branches(arguments, branch):
            if is_default_branch(directory, target):
                return f"This would push to the default branch, `{target}`."
    return None


def shell_problem(command, cwd):
    switched = {}
    for words in simple_commands(command):
        words = without_prefixes(without_redirects(words))
        if not words:
            continue
        if words[0] == "cd":
            cwd = resolve_directory(words[1] if len(words) > 1 else "~", cwd)
            continue
        if os.path.basename(words[0]) != "git":
            continue
        directory, subcommand, arguments = split_git_options(words[1:], cwd)
        if directory is None:
            continue
        repository = git(directory, "rev-parse", "--show-toplevel")
        branch = switched.get(repository) or current_branch(directory)
        if not repository or not branch:
            continue
        if subcommand in ("switch", "checkout"):
            switched[repository] = branch_after_switch(directory, arguments) or branch
            continue
        problem = git_problem(directory, subcommand, arguments, branch)
        if problem:
            return problem
    return None


def find_problem(event):
    tool_input = event.get("tool_input", {})
    cwd = event.get("cwd") or os.getcwd()
    if event.get("tool_name") == "Bash":
        try:
            return shell_problem(tool_input.get("command", ""), cwd)
        except ValueError:  # shlex could not parse the quoting
            return None
    file_path = tool_input.get("file_path") or tool_input.get("notebook_path")
    return edit_problem(file_path, cwd) if file_path else None


def main():
    problem = find_problem(json.load(sys.stdin))
    if problem:
        print(
            f"Blocked by the ongoing-development rule: {problem} "
            "Create or switch to a feature branch first (`git switch -c feature/<name>`). "
            "If the user asked for this on the default branch, ask them to run it. Do not work around this check.",
            file=sys.stderr,
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
