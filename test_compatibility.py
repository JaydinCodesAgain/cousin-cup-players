"""Run the public compatibility and practice acceptance suite in isolated mode."""

from dataclasses import replace
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit_history import audit, read_allowed
from cup3_public.compatibility import PLAYERS, REFEREE, Release, local_release, read_release, require_compatible
from cup3_public.contract import ARENAS, DISCIPLINES
from cup3_public.practice_arena import scrimmage
from cup3_public.practice_bank import examples


class Compatibility(unittest.TestCase):
    def setUp(self):
        self.players = local_release(ROOT, PLAYERS)
        self.referee = Release(REFEREE, "3.1.0", 3, "3.0",
                               self.players.contract_sha256, "3.1.0")

    def test_semver_accepts_compatible_patch_and_minor(self):
        for version in ("3.1.0", "3.1.9", "3.2.0", "3.10.0"):
            with self.subTest(version=version):
                require_compatible(self.referee, replace(self.players, version=version))

    def test_incompatible_kits_are_rejected(self):
        for changed in (
            {"version": "2.9.0"}, {"version": "3.0.9"}, {"version": "4.0.0"},
            {"version": "3.1"}, {"version": "03.1.0"}, {"version": "3.1.0-rc.1"},
            {"protocol": 4}, {"ruleset": "3.1"}, {"contract_sha256": "0" * 64},
        ):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                require_compatible(self.referee, replace(self.players, **changed))

    def test_referee_rejects_malformed_release_files(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "release.json"
            valid = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
            for data in [{"not": "metadata"}, {**valid, "protocol": True}, {**valid, "version": "2026.12"}]:
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.subTest(data=data), self.assertRaises(ValueError):
                    read_release(path, PLAYERS)
            path.write_bytes(b" " * 4097)
            with self.assertRaisesRegex(ValueError, "exceeds"):
                read_release(path, PLAYERS)

    def test_template_supports_current_practice_protocol(self):
        from agent_template import Agent

        agent = Agent()
        agent.reset()
        with self.assertRaises(ValueError):
            agent.initialise({"protocol": self.players.protocol + 1})
        agent.initialise({"protocol": self.players.protocol})
        cases = list(examples("kit-test"))
        self.assertEqual({q["discipline"] for q, _ in cases}, set(DISCIPLINES))
        answers = agent.solve(cases[0][0])
        self.assertEqual(answers["answers"]["result"], cases[0][1])
        self.assertTrue(0 <= answers["confidence"] <= 1)
        for arena in ARENAS:
            with self.subTest(arena=arena):
                _, faults = scrimmage(agent_with_protocol(Agent, self.players.protocol), "kit-test", arena)
                self.assertEqual(faults, 0)

    def test_local_agent_is_default_and_zip_can_practice(self):
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            for filename in ("practice.py", "agent_template.py", "release.json", "docs/SCORING.md"):
                dest = out / filename
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / filename, dest)
            shutil.copytree(ROOT / "cup3_public", out / "cup3_public", ignore=shutil.ignore_patterns("__pycache__"))
            command = [sys.executable, "-I", str(out / "practice.py"), "--own-code", "--only", "academic"]
            default = subprocess.check_output(command, cwd=out, text=True)
            personal = out / "my_agent.py"
            source = 'print("personal agent loaded")\n' + (out / "agent_template.py").read_text(encoding="utf-8-sig")
            personal.write_text(source, encoding="utf-8")
            own = subprocess.check_output(command, cwd=out, text=True)
            self.assertNotIn("personal agent loaded", default)
            self.assertIn("personal agent loaded", own)
            self.assertEqual(personal.read_text(encoding="utf-8"), source)

    def test_public_distributor_rejects_private_paths(self):
        for filename in ("my_agent.py", "dev/My_Agent.py", "official/paper.py",
                         "demo/quick/results.json", "private/model.pt", "docs/REFEREE.md"):
            with self.subTest(filename=filename), self.assertRaisesRegex(ValueError, "Private"):
                read_allowed("\n".join(sorted(["public-files.txt", filename])))

    @unittest.skipUnless((ROOT / ".git").exists() and shutil.which("git"), "Requires a Git checkout")
    def test_audit_every_git_commit(self):
        audit()


def agent_with_protocol(factory, protocol):
    agent = factory()
    agent.reset()
    agent.initialise({"protocol": protocol})
    return agent


if __name__ == "__main__":
    unittest.main(verbosity=2)
