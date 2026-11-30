"""Offline tests for collect.py and report.py with synthetic data (no network). Run: python3 -I test_trends.py"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect  # noqa: E402
import collect_http  # noqa: E402
import report  # noqa: E402


def fake_getter(url, sleep):
    if "get-sorts" in url:
        return {"sorts": [{"sortId": "top-trending", "sortDisplayName": "Top Trending"}, {"sortId": "up-and-coming", "sortDisplayName": "Up"}]}
    if "get-sort-content" in url:
        sid = "top-trending" if "top-trending" in url else "up-and-coming"
        base = 1 if sid == "top-trending" else 2
        return {"games": [{"universeId": base * 10 + i, "rootPlaceId": i, "name": f"Game {base}{i}", "playerCount": 1000 * (5 - i),
                           "totalUpVotes": 90, "totalDownVotes": 10, "genreL1": "Survival", "contentMaturity": "minimal", "isSponsored": False} for i in range(3)]}
    ids = url.split("universeIds=")[1].split(",")
    if "/votes" in url:
        return {"data": [{"id": int(i), "upVotes": 90, "downVotes": 10} for i in ids]}
    return {"data": [{"id": int(i), "name": f"Game {i}", "playing": 4000 + int(i), "visits": 1_000_000, "favoritedCount": 20_000,
                      "genre": "Survival" if int(i) % 2 else "Simulation", "created": "2026-11-01T00:00:00.000Z",
                      "updated": "2026-11-29T00:00:00.000Z", "maxPlayers": 20, "price": None} for i in ids]}


class CollectTests(unittest.TestCase):
    def test_collect_is_deterministic_and_complete(self):
        a = collect.collect(["top-trending", "up-and-coming"], 0, getter=fake_getter)
        b = collect.collect(["top-trending", "up-and-coming"], 0, getter=fake_getter)
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))
        self.assertEqual(len(a["details"]), 6)
        self.assertEqual(a["sorts"]["top-trending"]["games"][0]["rank"], 1)

    def test_unknown_sort_is_reported_not_fatal(self):
        snap = collect.collect(["top-trending", "nope"], 0, getter=fake_getter)
        self.assertIn("error", snap["sorts"]["nope"])
        self.assertEqual(snap["sorts"]["nope"]["games"], [])

    def test_batches_of_fifty(self):
        calls = []

        def getter(url, sleep):
            calls.append(url)
            if "get-sorts" in url:
                return {"sorts": [{"sortId": "s"}]}
            if "get-sort-content" in url:
                return {"games": [{"universeId": i, "name": "g", "playerCount": 1} for i in range(1, 121)]}
            return {"data": []}

        collect.collect(["s"], 0, getter=getter)
        detail_calls = [c for c in calls if "universeIds=" in c and "/votes" not in c]
        self.assertEqual(len(detail_calls), 3)  # 120 games -> 50 + 50 + 20


class ReportTests(unittest.TestCase):
    def snap(self, ts, bump=0):
        s = collect.collect(["top-trending", "up-and-coming"], 0, getter=fake_getter)
        for d in s["details"].values():
            d["playing"] += bump
        s["collectedAt"] = ts
        return s

    def test_breakout_rule_and_ordering(self):
        rep = report.build(self.snap("2026-11-30T12:00:00Z"))
        names = [r["name"] for r in rep["breakout"]]
        self.assertEqual(len(names), 6)  # age 29d, playing>=3000, like 0.9
        self.assertEqual([r["playing"] for r in rep["topByPlaying"]], sorted([r["playing"] for r in rep["topByPlaying"]], reverse=True))
        self.assertAlmostEqual(sum(g["playingSharePct"] for g in rep["genreShare"]), 100.0, delta=0.2)

    def test_old_or_unliked_games_are_not_breakout(self):
        s = self.snap("2026-11-30T12:00:00Z")
        first = next(iter(s["details"]))
        s["details"][first]["created"] = "2020-01-01T00:00:00.000Z"
        s["votes"][list(s["details"])[1]] = {"up": 10, "down": 90}
        rep = report.build(s)
        self.assertEqual(len(rep["breakout"]), 4)

    def test_growth_needs_previous_snapshot(self):
        prev = self.snap("2026-11-30T00:00:00Z")
        cur = self.snap("2026-11-30T12:00:00Z", bump=400)
        rep = report.build(cur, prev)
        self.assertEqual(rep["comparedWith"], "2026-11-30T00:00:00Z")
        row = rep["topByPlaying"][0]
        self.assertIn("playingGrowthPct", row)
        self.assertGreater(row["playingGrowthPct"], 0)
        self.assertEqual(row["growthWindowHours"], 12.0)
        self.assertNotIn("playingGrowthPct", report.build(cur)["topByPlaying"][0])

    def test_report_is_stable_text(self):
        s = self.snap("2026-11-30T12:00:00Z")
        self.assertEqual(report.render(report.build(s), 5), report.render(report.build(s), 5))

    def test_cli_requires_data(self):
        with tempfile.TemporaryDirectory() as d:
            sys.argv = ["report.py", "--data", d]
            self.assertEqual(report.main(), 2)



class HttpSourceTests(unittest.TestCase):
    def test_devforum_ranks_and_sorts_tags(self):
        def getter(url, sleep):
            return {"topic_list": {"topics": [{"id": 1, "title": "A", "views": 10, "like_count": 2, "posts_count": 3, "created_at": "x", "category_id": 9, "tags": [{"name": "zeta"}, {"name": "alpha"}]}]}}

        snap = collect_http.collect_devforum(0, getter=getter)
        self.assertEqual(snap["periods"]["weekly"][0]["tags"], ["alpha", "zeta"])
        self.assertEqual(snap["periods"]["monthly"][0]["rank"], 1)

    def test_rolimons_sorted_and_capped(self):
        def getter(url, sleep):
            return {"success": True, "game_count": 3, "games": {"1": ["a", 5, "u"], "2": ["b", 50, "u"], "3": ["c", 5, "u"]}}

        snap = collect_http.collect_rolimons(0, getter=getter, keep=2)
        self.assertEqual([g["placeId"] for g in snap["games"]], ["2", "1"])  # ties break by id
        self.assertEqual(snap["gameCount"], 3)

    def test_rolimons_failure_is_an_error(self):
        with self.assertRaises(RuntimeError):
            collect_http.collect_rolimons(0, getter=lambda url, sleep: {"success": False})


class IsolatedRunTests(unittest.TestCase):
    def test_scripts_start_under_isolated_mode(self):
        import subprocess

        here = os.path.dirname(os.path.abspath(__file__))
        for script in ("collect.py", "collect_http.py", "report.py"):
            r = subprocess.run([sys.executable, "-I", os.path.join(here, script), "--help"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{script}: {r.stderr[-300:]}")


if __name__ == "__main__":
    unittest.main(verbosity=1)
