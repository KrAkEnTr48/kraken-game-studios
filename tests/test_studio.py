"""Offline CLI regression tests. All sample jobs and evidence are temporary."""
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from graphlib import TopologicalSorter
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skills" / "kraken-game-studios"
ASSETS = SKILL / "assets"


class StudioTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.board = self.root / "test run"

    def cli(self, script, *args, code=0):
        path = SKILL / "scripts" / (script + ".py")
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(path), *map(str, args)],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        return json.loads(result.stdout or result.stderr)

    def job(self, command, *args, code=0):
        return self.cli("studio", command, self.board, *args, code=code)

    def start(self, profile="art", brief="Liman nöbeti"):
        return self.job("init", "--brief", brief, "--profile", profile, "--slots", 1)

    def claim(self, role):
        packet = self.job("claim", role, "--worker", "builder")
        self.assertTrue(all(Path(p).is_file() for p in packet["read_only_guides"]))
        proof = Path(packet["write_only_under"]) / "proof.txt"
        proof.write_text(role, encoding="utf-8")
        return proof

    def submit(self, role, filename="proof.txt", code=0):
        return self.job("submit", role, "--attempt", 1, "--files", filename,
                        "--note", "Fixture ready", code=code)

    def accept(self, role, reviewer="reviewer", code=0):
        return self.job("accept", role, "--reviewer", reviewer,
                        "--note", "Checked fixture", code=code)

    def test_full_roster_and_order(self):
        self.assertIn("name: kraken-game-studios", (SKILL / "SKILL.md").read_text(encoding="utf-8").splitlines())
        roles = self.cli("studio", "catalog", "--profile", "full", "--verbose")["roles"]
        expected = {f"{team}{n}" for team in "PDGWAMUNQR" for n in range(1, 7)}
        self.assertEqual(set(roles), expected)
        self.assertEqual(len({row["team"] for row in roles.values()}), 10)
        graph = {role: row["depends"] for role, row in roles.items()}
        order = list(TopologicalSorter(graph).static_order())
        self.assertEqual(set(order), expected)
        self.assertEqual((order[0], order[-1]), ("P1", "R6"))
        self.assertIn("Q1", graph["G6"])
        self.assertEqual(set(graph["R6"]), expected - {"R6"})

    def test_prerequisites_slots_and_independent_review(self):
        self.assertEqual(self.start("full")["dispatch"], ["P1"])
        self.job("claim", "A1", "--worker", "artist", code=2)
        self.claim("P1")
        self.accept("P1", code=2)
        self.assertEqual(self.submit("P1")["state"], "review")
        self.assertEqual(self.job("next")["packets"], [])
        self.accept("P1", "BUILDER", code=2)
        self.accept("P1")
        self.claim("A1")
        self.job("claim", "P2", "--worker", "other", code=2)
        self.assertEqual(self.job("status")["available"], 0)

    def test_changes_invalidate_dependents_and_preserve_prior_attempt(self):
        self.start()
        for role in ("P1", "A1", "A3", "Q1"):
            proof = self.claim(role)
            if role == "A1":
                art_brief = proof
            self.submit(role)
            self.accept(role)
        self.assertTrue(self.job("status")["complete"])
        art_brief.write_text("A2", encoding="utf-8")
        status = self.job("status")
        self.assertFalse(status["complete"])
        self.assertEqual(status["counts"], {"accepted": 1, "stale": 3})
        self.job("retry", "A1", "--note", "Revise scale")
        self.assertEqual(self.job("status")["dispatch"], ["A1"])
        self.assertNotEqual(self.claim("A1"), art_brief)
        self.submit("A1", code=2)  # A delayed submission from the first attempt.
        self.assertEqual(art_brief.read_text(encoding="utf-8"), "A2")

    def test_submission_requires_local_nonempty_evidence(self):
        self.start()
        proof = self.claim("P1")
        proof.with_name("empty").touch()
        for path in ("missing", "empty", "../../../board.json", r"..\..\..\board.json", proof):
            with self.subTest(path=path):
                self.assertIn("error", self.submit("P1", path, code=2))
        self.submit("P1")
        proof.unlink()
        self.accept("P1", code=2)
        self.assertEqual(self.job("status")["states"]["P1"], "stale")

    def test_dashboard_escapes_brief_and_refuses_overwrite(self):
        brief = "</script><p>Example</p>"
        self.start(brief=brief)
        out = self.root / "board.html"
        self.cli("studio", "dashboard", out, "--run", self.board)
        html = out.read_text(encoding="utf-8")
        self.assertNotIn(brief, html)
        self.assertIn(r"\u003cp\u003eExample", html)
        self.cli("studio", "dashboard", out, code=2)
        self.assertEqual(out.read_text(encoding="utf-8"), html)

    def test_waves_are_replayable_and_respect_lane_limits(self):
        args = ("waves", "--seed", 22, "--players", 5, "--waves", 4)
        schedule = self.cli(*args)
        self.assertEqual(self.cli(*args), schedule)
        self.assertEqual([w["budget"] for w in schedule["waves"]], [22, 32, 43, 54])
        for wave in schedule["waves"]:
            events = wave["events"]
            self.assertEqual(sum(e["cost"] for e in events), wave["budget"])
            self.assertEqual(len({(e["at_ms"], e["lane"]) for e in events}), len(events))
            self.assertTrue(all(0 <= e["lane"] < 3 for e in events))

    def test_combat_inclusive_deadline(self):
        args = ("combat", ASSETS / "moves.csv", "--hz", 60, "--hp", 120, "--armor",
                15, "--window", 1150, "--sequence", "Sweep", "Slam", "--gap")
        self.assertTrue(self.cli(*args, 4)["sequence"]["target_defeated_by_deadline"])
        self.assertFalse(self.cli(*args, 5)["sequence"]["target_defeated_by_deadline"])

    def test_frame_stats(self):
        stats = self.cli("perf", ASSETS / "frames.csv", "--fps", 60)["input"]
        self.assertEqual((stats["p95_ms"], stats["misses"], stats["hitches"]), (35, 3, 1))

    def test_inventory_reads_zip_names_without_extraction(self):
        archive = self.root / "game.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("level/project.godot", "")
            z.writestr("level/ship.glb", "")
            z.writestr("../other.glb", "")
        report = self.cli("inventory", archive)
        self.assertEqual(report["scan"]["unsafe_ignored"], 1)
        self.assertEqual(report["counts"]["models"], 1)
        self.assertFalse((self.root / "level").exists())

    def test_glb_external_resources_and_truncation(self):
        path = self.root / "sample.glb"
        data = b'{"asset":{"version":"2.0"},"images":[{"uri":"external.png"}]}'
        data += b" " * (-len(data) % 4)
        path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 20 + len(data), len(data), b"JSON") + data)
        self.assertTrue(self.cli("inspect_glb", path, code=1)["blockers"])
        path.write_bytes(path.read_bytes()[:-1])
        self.assertIn("error", self.cli("inspect_glb", path, code=2))

    def test_release_requires_matching_build_and_evidence(self):
        checklist = self.root / "checks.csv"
        checklist.write_text("gate,build,required,status,evidence\nboot,v1,yes,pass,boot.log\n",
                             encoding="utf-8")
        args = ("release", checklist, "--build")
        self.assertIn("boot", self.cli(*args, "v1", code=1)["blockers"])
        (self.root / "boot.log").write_text("Started", encoding="utf-8")
        self.assertEqual(self.cli(*args, "v1")["blockers"], {})
        self.assertIn("error", self.cli(*args, "v2", code=2))


if __name__ == "__main__":
    unittest.main()
