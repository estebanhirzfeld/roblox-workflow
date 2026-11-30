"""collect_youtube.py: deterministic YouTube snapshot through the official Data API v3 (public data only).

Run:  YOUTUBE_API_KEY=... python3 -I collect_youtube.py --out ~/.local/share/roblox-trends [--days 7] [--query "roblox new game" ...]
The key comes ONLY from the YOUTUBE_API_KEY environment variable of the person running it. It is never read from a file,
printed, logged or put in an error message.
Quota: search.list = 100 units, videos.list = 1 unit per call (<= 50 ids). Default 8 queries ~ 810 units of the 10,000/day.
Writes <out>/youtube/<YYYY-MM-DD>/<HHMMSS>.json. Exit codes: 0 ok, 1 API/request failure, 2 no key or bad args.
"""
import argparse
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3"
UA = "roblox-workflow-trends/0.1 (research, low volume)"
DEFAULT_QUERIES = [
    "roblox new game",
    "roblox simulator",
    "roblox tycoon",
    "roblox obby",
    "roblox horror",
    "roblox best games this week",
    "roblox update trending",
    "roblox front page game",
]


class QuotaOrKeyError(RuntimeError):
    pass


def call(path, params, key, sleep, retries=3):
    """GET an API endpoint, retrying 429/5xx with backoff. The key is added here and is never part of an error message."""
    delay = 2.0
    for attempt in range(retries + 1):
        try:
            return _call_once(path, params, key, sleep)
        except urllib.error.HTTPError as err:
            if err.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(delay)
                delay *= 2
                continue
            raise _http_error(path, err) from None
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt < retries:
                time.sleep(delay)
                delay *= 2
                continue
            raise RuntimeError(f"{path}: network error {type(err).__name__}") from None
        except ValueError:
            raise RuntimeError(f"{path}: response was not valid JSON") from None
    raise RuntimeError(f"{path}: unreachable")


def _call_once(path, params, key, sleep):
    url = f"{API}/{path}?{urllib.parse.urlencode(dict(params, key=key))}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.load(resp)
    time.sleep(sleep)
    return body


def _http_error(path, err):
    try:
        detail = json.load(err)["error"]  # reads and consumes the body
        reason = ",".join(e.get("reason", "") for e in detail.get("errors", [])) or "unknown"
        message = detail.get("message", "")
    except Exception:
        reason, message = "unknown", ""
    finally:
        err.close()
    if err.code in (400, 403):
        return QuotaOrKeyError(f"{path}: HTTP {err.code} ({reason}) {message}")
    return RuntimeError(f"{path}: HTTP {err.code} ({reason})")


def collect(queries, days, key, now, sleep, getter=call):
    after = (now - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = {}  # videoId -> list of queries that found it
    for q in queries:
        data = getter("search", {"part": "snippet", "type": "video", "q": q, "order": "viewCount", "publishedAfter": after, "maxResults": 25, "relevanceLanguage": "en", "safeSearch": "moderate"}, key, sleep)
        for item in data.get("items", []):
            vid = item.get("id", {}).get("videoId")
            if vid:
                found.setdefault(vid, []).append(q)
    ids = sorted(found)
    videos = {}
    for i in range(0, len(ids), 50):
        data = getter("videos", {"part": "snippet,statistics", "id": ",".join(ids[i : i + 50])}, key, sleep)
        for v in data.get("items", []):
            st, sn = v.get("statistics", {}), v.get("snippet", {})
            videos[v["id"]] = {
                "title": sn.get("title"),
                "channelId": sn.get("channelId"),
                "channelTitle": sn.get("channelTitle"),
                "publishedAt": sn.get("publishedAt"),
                "views": int(st.get("viewCount", 0)),
                "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)),
                "queries": sorted(found.get(v["id"], [])),
            }
    return {"schema": 1, "source": "youtube", "windowDays": days, "queries": sorted(queries), "videos": videos}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--query", action="append", help="repeatable; defaults to the built-in list")
    p.add_argument("--sleep", type=float, default=0.5)
    p.add_argument("--now")
    a = p.parse_args()
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        print("no key: export YOUTUBE_API_KEY in your shell, then run again", file=sys.stderr)
        return 2
    now = datetime.datetime.fromisoformat(a.now) if a.now else datetime.datetime.now(datetime.timezone.utc)
    try:
        snap = collect(a.query or DEFAULT_QUERIES, a.days, key, now, a.sleep)
    except QuotaOrKeyError as err:
        print(f"key or quota problem: {err}", file=sys.stderr)
        return 1
    except RuntimeError as err:
        print(f"collect failed: {err}", file=sys.stderr)
        return 1
    snap["collectedAt"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    folder = os.path.join(os.path.expanduser(a.out), "youtube", now.strftime("%Y-%m-%d"))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, now.strftime("%H%M%S") + ".json")
    with open(path, "w") as f:
        json.dump(snap, f, indent=1, sort_keys=True, ensure_ascii=False)
    print(f"wrote {path} ({len(snap['videos'])} videos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
