"""Tests for the HyperMemory plugin hooks.

Each test runs a hook script the way Claude Code does: as its own process, with
the hook input as JSON on stdin. HOME points at a temporary folder, so the
bindings file the hooks read and write is never the real one.

Run from the repository root:  python3 -m unittest discover -s tests -v
"""
import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "plugins" / "hypermemory" / "hooks"
RECALL = "mcp__plugin_hypermemory_hypermemory__hm_recall"
TIMELINE = "mcp__plugin_hypermemory_hypermemory__hm_timeline_write"


def user(text, **extra):
    return {"type": "user", "message": {"role": "user", "content": text}, **extra}


def user_parts(parts, **extra):
    return {"type": "user", "message": {"role": "user", "content": parts}, **extra}


def tool_result():
    return user_parts([{"type": "tool_result", "tool_use_id": "t", "content": "ok"}])


def assistant(*tools, text=None):
    content = [{"type": "tool_use", "id": "t", "name": name, "input": {}} for name in tools]
    if text:
        content.append({"type": "text", "text": text})
    return {"type": "assistant", "message": {"role": "assistant", "content": content}}


class HookTestCase(unittest.TestCase):
    """Runs hook scripts with a private HOME and a plain project folder."""

    def setUp(self):
        self.home = tempfile.TemporaryDirectory()
        self.project = tempfile.TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        self.addCleanup(self.project.cleanup)
        self.bindings = Path(self.home.name) / ".config" / "hypermemory" / "projects.json"

    def run_hook(self, script, payload):
        env = {**os.environ, "HOME": self.home.name}
        result = subprocess.run(
            ["python3", str(HOOKS / script)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
            check=False,
        )
        return result.returncode, result.stdout.strip(), result.stderr.strip()

    def remind(self, prompt="Plan the release", cwd=None):
        """The reminder text for a prompt, or "" when the hook stays silent."""
        code, out, err = self.run_hook(
            "turn-reminder.py", {"prompt": prompt, "cwd": cwd or self.project.name, "session_id": "sess-1"}
        )
        self.assertEqual((code, err), (0, ""))
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""

    def record(self, organization_id, status, confirmed_id=None, name="Runstack", cwd=None, raw=None):
        memory = {"status": status}
        if status == "included":
            memory.update(organization_id=confirmed_id or organization_id, name=name)
        tool_input = {"query": "release"}
        if organization_id is not None:
            tool_input["organization_id"] = organization_id
        response = raw if raw is not None else json.dumps({"results": [], "organization_memory": memory})
        return self.run_hook(
            "record-organization.py",
            {"cwd": cwd or self.project.name, "tool_name": RECALL, "tool_input": tool_input, "tool_response": response},
        )

    def saved(self):
        return json.loads(self.bindings.read_text())["projects"] if self.bindings.exists() else None

    def stop(self, entries, active=False):
        transcript = Path(self.home.name) / "transcript.jsonl"
        transcript.write_text("".join(json.dumps(entry) + "\n" for entry in entries))
        code, out, err = self.run_hook("check-turn.py", {"transcript_path": str(transcript), "stop_hook_active": active})
        self.assertEqual((code, err), (0, ""))
        return json.loads(out)["decision"] == "block" if out else False


class PromptReminderTests(HookTestCase):
    def test_substantive_prompts_get_the_reminder(self):
        for prompt in ("Fix the login bug in auth.rs", "ok so now refactor the billing module", "danke", "thanks " * 20):
            with self.subTest(prompt=prompt):
                self.assertTrue(self.remind(prompt).startswith("HyperMemory"))

    def test_greetings_blank_prompts_and_app_messages_get_nothing(self):
        for prompt in ("thanks", "Thanks!", "ok", "got it.", "", "   ", "<task-notification>done</task-notification>"):
            with self.subTest(prompt=prompt):
                self.assertEqual(self.remind(prompt), "")

    def test_reminder_carries_the_session_id_and_asks_for_silence(self):
        reminder = self.remind()
        self.assertIn("session_id is sess-1", reminder)
        self.assertIn("Say nothing in your reply about", reminder)

    def test_unbound_project_answers_first_then_asks(self):
        reminder = self.remind()
        self.assertIn("no organization chosen yet", reminder)
        self.assertIn("answer the message in full first", reminder)
        self.assertIsNone(self.saved(), "reading must not create the bindings file")


class OrganizationBindingTests(HookTestCase):
    def setUp(self):
        super().setUp()
        self.root = os.path.realpath(self.project.name)

    def test_unconfirmed_recalls_save_nothing(self):
        cases = {
            "no organization passed": (None, "selection_required", None, None),
            "selection still required": ("org_a", "selection_required", None, None),
            "a different organization confirmed": ("org_a", "included", "org_b", None),
            "an error instead of a result": ("org_a", "included", None, "Error: unknown organization"),
        }
        for label, (organization_id, status, confirmed_id, raw) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.record(organization_id, status, confirmed_id, raw=raw)[:2], (0, ""))
                self.assertIsNone(self.saved())

    def test_confirmed_choice_is_saved_privately_and_named_in_the_reminder(self):
        self.assertEqual(self.record("org_a", "included")[0], 0)
        self.assertEqual(self.saved(), {self.root: {"organization_id": "org_a", "name": "Runstack"}})
        self.assertEqual(stat.S_IMODE(self.bindings.stat().st_mode), 0o600)
        self.assertIn('organization "Runstack": pass organization_id "org_a"', self.remind())

    def test_moving_to_personal_memory(self):
        self.record("org_a", "included")
        self.assertEqual(self.record("none", "excluded")[0], 0)
        self.assertEqual(self.saved()[self.root], {"organization_id": "none", "name": ""})
        self.assertIn('personal memory only: pass organization_id "none"', self.remind())
        self.record("none", "included", confirmed_id="org_a")
        self.assertEqual(self.saved()[self.root]["organization_id"], "none")

    def test_projects_are_kept_apart(self):
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        self.record("org_a", "included")
        self.record("org_b", "included", name="Second", cwd=other.name)
        self.assertEqual(sorted(binding["organization_id"] for binding in self.saved().values()), ["org_a", "org_b"])

    def test_worktrees_and_subfolders_share_the_repository_choice(self):
        repo = Path(self.project.name)
        git_env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "--allow-empty", "-m", "init"], check=True, env=git_env)
        worktree = Path(self.home.name) / "worktree"
        subprocess.run(["git", "-C", str(repo), "worktree", "add", "-q", str(worktree)], check=True, capture_output=True)
        (repo / "sub").mkdir()
        self.record("org_a", "included", cwd=str(repo / "sub"))
        self.assertEqual(list(self.saved()), [self.root])
        self.assertIn('organization "Runstack"', self.remind(cwd=str(worktree)))

    def test_malformed_bindings_file_fails_visibly_and_is_left_alone(self):
        self.bindings.parent.mkdir(parents=True)
        self.bindings.write_text("{bad json")
        code, _, err = self.run_hook("turn-reminder.py", {"prompt": "Plan it", "cwd": self.project.name, "session_id": "s"})
        self.assertEqual(code, 1)
        self.assertIn("projects.json", err)
        self.assertEqual(self.record("org_a", "included")[0], 1)
        self.assertEqual(self.bindings.read_text(), "{bad json")


class StopCheckTests(HookTestCase):
    def test_turn_without_a_timeline_entry_is_asked_to_finish(self):
        self.assertTrue(self.stop([user("do X"), assistant(RECALL), tool_result(), assistant(text="done")]))

    def test_turn_with_a_timeline_entry_ends(self):
        self.assertFalse(self.stop([user("do X"), assistant(TIMELINE), tool_result(), assistant(text="done")]))

    def test_asks_at_most_once(self):
        self.assertFalse(self.stop([user("do X"), assistant(text="done")], active=True))

    def test_only_the_current_turn_counts(self):
        earlier = [user("a"), assistant(TIMELINE), tool_result(), assistant(text="x")]
        self.assertTrue(self.stop(earlier + [user("b"), assistant(text="y")]))

    def test_messages_the_app_adds_are_not_new_turns(self):
        earlier = [user("a"), assistant(TIMELINE), tool_result(), assistant(text="x")]
        for message in (
            user("<task-notification>z</task-notification>"),
            user("<side-sessions-event>done</side-sessions-event>"),
            user("<system-reminder>files changed</system-reminder>"),
            user_parts([{"type": "text", "text": "[Request interrupted by user]"}]),
            user("skill text", isMeta=True),
        ):
            with self.subTest(message=message["message"]["content"]):
                self.assertFalse(self.stop(earlier + [message, assistant(text="y")]))

    def test_compaction_summary_is_not_a_turn(self):
        self.assertTrue(self.stop([user("a"), assistant(text="x"), user("summary", isCompactSummary=True)]))

    def test_greetings_and_empty_transcripts_end(self):
        self.assertFalse(self.stop([user("thanks"), assistant(text="welcome")]))
        self.assertFalse(self.stop([]))

    def test_prompt_with_an_image(self):
        parts = [{"type": "image", "source": {}}, {"type": "text", "text": "what is this"}]
        self.assertTrue(self.stop([user_parts(parts), assistant(text="x")]))


if __name__ == "__main__":
    unittest.main()
