"""Offline tests for collect.py and report.py with synthetic data (no network). Run: python3 -I test_trends.py"""
import json
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True  # python -I ignores PYTHONDONTWRITEBYTECODE; keep the repo free of .pyc

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect  # noqa: E402
import collect_http  # noqa: E402
import collect_youtube  # noqa: E402
import report_youtube  # noqa: E402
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


    def test_breakout_playing_floor_is_enforced(self):
        s = self.snap("2026-11-30T12:00:00Z")
        for d in s["details"].values():
            d["playing"] = 2999  # just under BREAKOUT_MIN_PLAYING
        self.assertEqual(report.build(s)["breakout"], [])
        for d in s["details"].values():
            d["playing"] = 3000
        self.assertEqual(len(report.build(s)["breakout"]), 6)

    def test_main_picks_the_baseline_at_least_six_hours_older(self):
        with tempfile.TemporaryDirectory() as d:
            for ts, bump, folder in (("2026-11-30T00:00:00Z", 0, "2026-11-30/000000"), ("2026-11-30T10:00:00Z", 100, "2026-11-30/100000"), ("2026-11-30T12:00:00Z", 400, "2026-11-30/120000")):
                path = os.path.join(d, folder + ".json")
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as fh:
                    json.dump(self.snap(ts, bump), fh)
            sys.argv = ["report.py", "--data", d, "--json"]
            import io
            import contextlib

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(report.main(), 0)
            rep = json.loads(buf.getvalue())
            # 10:00 is only 2 h older than 12:00 and must be skipped; 00:00 is 12 h older
            self.assertEqual(rep["comparedWith"], "2026-11-30T00:00:00Z")
            self.assertEqual(rep["topByPlaying"][0]["growthWindowHours"], 12.0)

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

    def test_rolimons_keep_zero_stores_everything(self):
        def getter(url, sleep):
            return {"success": True, "game_count": 3, "games": {"1": ["a", 1, "u"], "2": ["b", 2, "u"], "3": ["c", 3, "u"]}}

        self.assertEqual(len(collect_http.collect_rolimons(0, getter=getter, keep=0)["games"]), 3)

    def test_rolimons_failure_is_an_error(self):
        with self.assertRaises(RuntimeError):
            collect_http.collect_rolimons(0, getter=lambda url, sleep: {"success": False})


class YoutubeTests(unittest.TestCase):
    def getter(self, path, params, key, sleep):
        if path == "search":
            return {"items": [{"id": {"videoId": "b"}}, {"id": {"videoId": "a"}}]} if params["q"] == "q1" else {"items": [{"id": {"videoId": "a"}}, {"id": {}}]}
        return {"items": [{"id": i, "snippet": {"title": i, "channelId": "c", "channelTitle": "C", "publishedAt": "x"}, "statistics": {"viewCount": "10", "likeCount": "2"}} for i in params["id"].split(",")]}

    def test_collect_dedupes_sorts_and_records_queries(self):
        import datetime as dt

        snap = collect_youtube.collect(["q2", "q1"], 7, "K", dt.datetime(2026, 11, 30, tzinfo=dt.timezone.utc), 0, getter=self.getter)
        self.assertEqual(sorted(snap["videos"]), ["a", "b"])
        self.assertEqual(snap["videos"]["a"]["queries"], ["q1", "q2"])
        self.assertEqual(snap["videos"]["a"]["views"], 10)
        self.assertEqual(snap["videos"]["a"]["comments"], 0)  # missing statistic -> 0
        self.assertEqual(snap["queries"], ["q1", "q2"])

    def test_key_is_never_in_the_error_text(self):
        import io
        import urllib.error

        def boom(req, timeout=0):
            raise urllib.error.HTTPError(req.full_url, 403, "x", {}, io.BytesIO(b'{"error":{"message":"quota","errors":[{"reason":"quotaExceeded"}]}}'))

        orig = collect_youtube.urllib.request.urlopen
        collect_youtube.urllib.request.urlopen = boom
        try:
            with self.assertRaises(collect_youtube.QuotaOrKeyError) as ctx:
                collect_youtube.call("search", {"q": "x"}, "SECRETKEY123", 0)
        finally:
            collect_youtube.urllib.request.urlopen = orig
        self.assertNotIn("SECRETKEY123", str(ctx.exception))
        self.assertIn("quotaExceeded", str(ctx.exception))


    def _patched(self, outcomes):
        import io
        import urllib.error

        calls = {"n": 0}

        def fake(req, timeout=0):
            item = outcomes[min(calls["n"], len(outcomes) - 1)]
            calls["n"] += 1
            if isinstance(item, int):
                raise urllib.error.HTTPError(req.full_url, item, "x", {}, io.BytesIO(b'{"error":{"message":"m","errors":[{"reason":"r"}]}}'))

            class R:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def read(self, *a):
                    return item

            return R()

        return fake, calls

    def test_429_is_retried_with_backoff_then_succeeds(self):
        fake, calls = self._patched([429, 429, b'{"items": []}'])
        orig, orig_sleep = collect_youtube.urllib.request.urlopen, collect_youtube.time.sleep
        collect_youtube.urllib.request.urlopen, collect_youtube.time.sleep = fake, lambda s: None
        try:
            self.assertEqual(collect_youtube.call("search", {}, "K", 0), {"items": []})
        finally:
            collect_youtube.urllib.request.urlopen, collect_youtube.time.sleep = orig, orig_sleep
        self.assertEqual(calls["n"], 3)

    def test_403_is_not_retried_and_bad_json_is_a_runtime_error(self):
        fake, calls = self._patched([403])
        orig, orig_sleep = collect_youtube.urllib.request.urlopen, collect_youtube.time.sleep
        collect_youtube.urllib.request.urlopen, collect_youtube.time.sleep = fake, lambda s: None
        try:
            with self.assertRaises(collect_youtube.QuotaOrKeyError):
                collect_youtube.call("search", {}, "K", 0)
            self.assertEqual(calls["n"], 1)
            fake2, _ = self._patched([b"not json"])
            collect_youtube.urllib.request.urlopen = fake2
            with self.assertRaises(RuntimeError):
                collect_youtube.call("search", {}, "K", 0)
        finally:
            collect_youtube.urllib.request.urlopen, collect_youtube.time.sleep = orig, orig_sleep

    def test_no_key_exits_2(self):
        old = os.environ.pop("YOUTUBE_API_KEY", None)
        try:
            with tempfile.TemporaryDirectory() as d:
                sys.argv = ["collect_youtube.py", "--out", d]
                self.assertEqual(collect_youtube.main(), 2)
        finally:
            if old is not None:
                os.environ["YOUTUBE_API_KEY"] = old


class YoutubeReportTests(unittest.TestCase):
    def snaps(self):
        yt = {"collectedAt": "2026-11-30T12:00:00Z", "windowDays": 7, "videos": {
            "v1": {"title": "I played Steal An Egg for 24h", "channelTitle": "A", "publishedAt": "2026-11-29T12:00:00Z", "views": 1000, "likes": 10},
            "v2": {"title": "my best trail #stealanegg #shorts", "channelTitle": "B", "publishedAt": "2026-11-30T00:00:00Z", "views": 500, "likes": 5},
            "v3": {"title": "Mean girl story", "channelTitle": "A", "publishedAt": "2026-11-28T12:00:00Z", "views": 4000, "likes": 1},
            "v4": {"title": "tycoon time", "channelTitle": "C", "publishedAt": "2026-11-30T11:00:00Z", "views": 90, "likes": 1}}}
        rb = {"collectedAt": "2026-11-30T11:00:00Z", "details": {"1": {"name": "[NEW] Steal An Egg", "playing": 600000, "genre": "All"}, "2": {"name": "Tycoon", "playing": 5, "genre": "All"}}}
        return yt, rb

    def test_title_and_hashtag_matching(self):
        rep = report_youtube.build(*self.snaps())
        self.assertEqual([g["game"] for g in rep["games"]], ["[NEW] Steal An Egg"])
        g = rep["games"][0]
        self.assertEqual((g["videos"], g["views"], g["channels"], g["playing"]), (2, 1500, 2, 600000))
        self.assertEqual(rep["matchedVideos"], 2)


    def test_whole_word_boundary(self):
        yt, rb = self.snaps()
        yt["videos"]["v5"] = {"title": "steal an eggplant recipe", "channelTitle": "D", "publishedAt": "2026-11-30T00:00:00Z", "views": 77, "likes": 1}
        rep = report_youtube.build(yt, rb)
        self.assertEqual(rep["games"][0]["videos"], 2)  # 'eggplant' must not count as 'egg'

    def test_malformed_date_gives_no_velocity_not_a_crash(self):
        yt, rb = self.snaps()
        yt["videos"]["v6"] = {"title": "some video", "channelTitle": "E", "publishedAt": "not a date", "views": 5, "likes": 0}
        rep = report_youtube.build(yt, rb)
        row = next(r for r in rep["fastestUnmatched"] if r["id"] == "v6")
        self.assertIsNone(row["viewsPerDay"])

    def test_generic_name_is_ignored(self):
        rep = report_youtube.build(*self.snaps())
        self.assertNotIn("Tycoon", [g["game"] for g in rep["games"]])  # only generic words: cannot identify a game
        self.assertEqual(rep["matchedVideos"], 2)

    def test_velocity_and_shares(self):
        rep = report_youtube.build(*self.snaps())
        self.assertEqual(rep["fastestUnmatched"][0]["id"], "v3")
        self.assertEqual(rep["shortsHashtagSharePct"], 25.0)


class IsolatedRunTests(unittest.TestCase):
    def test_scripts_start_under_isolated_mode(self):
        import subprocess

        here = os.path.dirname(os.path.abspath(__file__))
        for script in ("collect.py", "collect_http.py", "collect_youtube.py", "report.py", "report_youtube.py"):
            r = subprocess.run([sys.executable, "-B", "-I", os.path.join(here, script), "--help"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{script}: {r.stderr[-300:]}")


if __name__ == "__main__":
    unittest.main(verbosity=1)
