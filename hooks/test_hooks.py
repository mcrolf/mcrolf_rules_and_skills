#!/usr/bin/env python3
"""Run with: python3 hooks/test_hooks.py"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

HOOKS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HOOKS)
EM_DASH = "\u2014"
BLOCKED, ALLOWED = 2, 0


def run_hook(script, event):
    return subprocess.run([os.path.join(HOOKS, script)], input=json.dumps(event), capture_output=True, text=True)


def git(directory, *args):
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", "-C", directory, *identity, *args], check=True, capture_output=True)


class ProtectDefaultBranch(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.on_main = self.make_repo("on main", "main")
        self.on_feature = self.make_repo("on-feature", "main")
        git(self.on_feature, "switch", "-c", "feature/x")

    def make_repo(self, name, branch):
        path = os.path.join(self.root, name)
        os.mkdir(path)
        git(path, "init", "-b", branch)
        with open(os.path.join(path, ".gitignore"), "w") as file:
            file.write("ignored.txt\n")
        git(path, "add", ".")
        git(path, "commit", "-m", "first")
        return path

    def edit(self, path, cwd=None):
        event = {"tool_name": "Edit", "cwd": cwd or self.root, "tool_input": {"file_path": path}}
        return run_hook("protect-default-branch.py", event).returncode

    def shell(self, command, cwd):
        event = {"tool_name": "Bash", "cwd": cwd, "tool_input": {"command": command}}
        return run_hook("protect-default-branch.py", event).returncode

    def test_edits(self):
        link = os.path.join(self.root, "link.md")
        os.symlink(os.path.join(self.on_main, "a.md"), link)
        cases = [
            (os.path.join(self.on_main, "a.md"), BLOCKED),
            (os.path.join(self.on_main, "new/folder/a.md"), BLOCKED),
            (link, BLOCKED),
            (os.path.join(self.on_main, "ignored.txt"), ALLOWED),
            (os.path.join(self.on_feature, "a.md"), ALLOWED),
            (os.path.join(self.root, "outside.md"), ALLOWED),
        ]
        for path, expected in cases:
            with self.subTest(path=path):
                self.assertEqual(self.edit(path), expected)

    def test_other_default_branch_names(self):
        self.assertEqual(self.edit(os.path.join(self.make_repo("old", "master"), "a.md")), BLOCKED)
        trunk = self.make_repo("trunk-repo", "trunk")
        self.assertEqual(self.edit(os.path.join(trunk, "a.md")), ALLOWED)
        git(trunk, "update-ref", "refs/remotes/origin/trunk", "HEAD")
        git(trunk, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        self.assertEqual(self.edit(os.path.join(trunk, "a.md")), BLOCKED)

    def test_new_repository_without_commits(self):
        path = os.path.join(self.root, "new")
        os.mkdir(path)
        git(path, "init", "-b", "main")
        self.assertEqual(self.edit(os.path.join(path, "a.md")), ALLOWED)
        self.assertEqual(self.shell("git commit -m first", path), ALLOWED)

    def test_shell_on_default_branch(self):
        cases = [
            ("git commit -m 'x'", BLOCKED),
            ("git add . && git commit -m \"it's done\"", BLOCKED),
            ("git status\ngit commit -m x", BLOCKED),
            ("GIT_EDITOR=true git -c a.b=c commit", BLOCKED),
            ("git push", BLOCKED),
            ("git push > log 2>&1", BLOCKED),
            ("git push -u origin HEAD 2>&1 | tail -3", BLOCKED),
            ("git push --all origin", BLOCKED),
            ("git push origin feature/x", ALLOWED),
            ("git push --tags", ALLOWED),
            ("git commit --dry-run", ALLOWED),
            ("git switch -c feature/y && git commit -m x && git push -u origin HEAD", ALLOWED),
            ("git checkout -b feature/y; git commit -m x", ALLOWED),
            ("git status && git log", ALLOWED),
            ("echo 'git commit'", ALLOWED),
            ("cat > notes <<'EOF'\ndon't run\ngit push origin main\nEOF\nls", ALLOWED),
            ("cat > notes <<'EOF'\ntext\nEOF\ngit commit -m x", BLOCKED),
        ]
        for command, expected in cases:
            with self.subTest(command=command):
                self.assertEqual(self.shell(command, self.on_main), expected)

    def test_shell_on_feature_branch(self):
        cases = [
            ("git commit -m x && git push -u origin HEAD", ALLOWED),
            ("git push origin main", BLOCKED),
            ("git push origin HEAD:main", BLOCKED),
            ("git push origin +HEAD:refs/heads/main", BLOCKED),
            ("git push origin --delete main", BLOCKED),
            ("git switch main && git commit -m x", BLOCKED),
            (f"cd '{self.on_main}' && git commit -m x", BLOCKED),
            (f"git -C '{self.on_main}' commit -m x", BLOCKED),
            ("cd \"$(mktemp -d)\" && git commit -m x", ALLOWED),
        ]
        for command, expected in cases:
            with self.subTest(command=command):
                self.assertEqual(self.shell(command, self.on_feature), expected)


class FlagEmDashes(unittest.TestCase):
    def check(self, tool_input, tool_response=None):
        event = {"tool_input": {"file_path": "a.md", **tool_input}, "tool_response": tool_response}
        return run_hook("flag-em-dashes.py", event).returncode

    def test_edits(self):
        self.assertEqual(self.check({"old_string": "a", "new_string": f"a {EM_DASH} b"}), BLOCKED)
        self.assertEqual(self.check({"old_string": f"a {EM_DASH} b", "new_string": f"c {EM_DASH} b"}), ALLOWED)
        self.assertEqual(self.check({"old_string": "a", "new_string": "a, b"}), ALLOWED)

    def test_writes(self):
        text = f"a {EM_DASH} b"
        self.assertEqual(self.check({"content": text}), BLOCKED)
        self.assertEqual(self.check({"content": text}, {"originalFile": None}), BLOCKED)
        self.assertEqual(self.check({"content": text + " c"}, {"originalFile": text}), ALLOWED)


class PreCommit(unittest.TestCase):
    def test_stops_a_stale_copy(self):
        with tempfile.TemporaryDirectory() as root:
            copy = os.path.join(root, "repo")
            shutil.copytree(REPO, copy, ignore=shutil.ignore_patterns(".git"))
            git(copy, "init", "-b", "feature/x")
            hook = os.path.join(copy, ".githooks", "pre-commit")
            self.assertEqual(subprocess.run([hook], cwd=copy, capture_output=True).returncode, 0)
            with open(os.path.join(copy, "rules", "writing.md"), "a") as file:
                file.write("changed\n")
            self.assertEqual(subprocess.run([hook], cwd=copy, capture_output=True).returncode, 1)


class LoadSharedRules(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home)
        self.write(".agents/AGENTS.md", "# Top\n\n@~/.agents/rules/b.md\n@~/.agents/rules/gone.md\n")
        self.write(".agents/rules/a.md", "---\nalwaysApply: true\n---\n\nRule A")
        self.write(".agents/rules/b.md", "Rule B")
        self.write(".agents/skills/demo/SKILL.md", "---\nname: demo\ndescription: >-\n  Does\n  things\n---\nBody")

    def write(self, name, text):
        path = os.path.join(self.home, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as file:
            file.write(text)
        return path

    def run_loader(self, target, event=None):
        result = subprocess.run([os.path.join(HOOKS, "load-shared-rules.py"), target], input=json.dumps(event or {}),
                                capture_output=True, text=True, check=True, env={**os.environ, "HOME": self.home})
        return json.loads(result.stdout)

    def test_loads_every_rule_and_skill(self):
        text = self.run_loader("cursor")["additional_context"]
        self.assertLess(text.index("Rule B"), text.index("Rule A"))
        self.assertNotIn("alwaysApply", text)
        self.assertIn("Could not read ~/.agents/rules/gone.md", text)
        self.assertIn("~/.agents/skills/demo/SKILL.md (Does things)", text)

    def test_points_to_rules_that_do_not_fit(self):
        self.write(".agents/rules/c.md", "x" * 70000)
        text = self.run_loader("cursor")["additional_context"]
        self.assertIn("did not fit here. Read each one before you start:\n- ~/.agents/rules/c.md", text)

    def test_reports_missing_instructions(self):
        os.remove(os.path.join(self.home, ".agents/AGENTS.md"))
        self.assertIn("Could not read ~/.agents/AGENTS.md", self.run_loader("cursor")["additional_context"])

    def test_codex_skips_a_resume_that_has_the_rules(self):
        def codex(source, transcript=None, name="SessionStart"):
            return self.run_loader("codex", {"hook_event_name": name, "source": source, "transcript_path": transcript})

        first = codex("startup")["hookSpecificOutput"]
        self.assertEqual(first["hookEventName"], "SessionStart")
        self.assertEqual(codex(None, name="SubagentStart")["hookSpecificOutput"]["hookEventName"], "SubagentStart")
        self.assertIn("hookSpecificOutput", codex("resume"))
        saved = json.dumps({"type": "response_item", "text": first["additionalContext"]}) + "\n"
        transcript = self.write("t.jsonl", saved)
        self.assertEqual(codex("resume", transcript), {})
        self.write("t.jsonl", saved + '{"type":"compacted"}\n')
        self.assertIn("hookSpecificOutput", codex("resume", transcript))
        self.write("t.jsonl", saved)
        self.write(".agents/rules/b.md", "Rule B changed")
        self.assertIn("hookSpecificOutput", codex("resume", transcript))


if __name__ == "__main__":
    unittest.main()
