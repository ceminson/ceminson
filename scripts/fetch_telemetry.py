#!/usr/bin/env python3
"""Fetch live public telemetry & contribution calendar for github.com/ceminson.

Pure Python 3.9+ stdlib only (no pip dependencies). Runs daily via GitHub Actions.
Never exposes private repository names or metadata.
"""
from __future__ import annotations

import datetime
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "telemetry.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from archival_calendar import istanbul_today  # noqa: E402

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    repositories(first: 50, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        stargazerCount
        latestRelease { tagName }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_graphql(token: str, login: str) -> dict:
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "ceminson-profile-telemetry",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    login = os.environ.get("GITHUB_ACTOR_OWNER", "ceminson")
    if not token:
        print("WARN: No GITHUB_TOKEN set; keeping existing data/telemetry.json")
        return

    user = fetch_graphql(token, login)
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks_raw = cal["weeks"]
    days_all = [d for w in weeks_raw for d in w["contributionDays"]]
    public_nodes = user["repositories"]["nodes"]

    # Calculate current & longest streaks cleanly
    cur_streak = 0
    for idx, d in enumerate(reversed(days_all)):
        if d["contributionCount"] > 0:
            cur_streak += 1
        else:
            if idx == 0:
                continue
            break

    best_streak = 0
    run = 0
    for d in days_all:
        if d["contributionCount"] > 0:
            run += 1
            best_streak = max(best_streak, run)
        else:
            run = 0

    busiest = max(days_all, key=lambda x: x["contributionCount"]) if days_all else {"date": istanbul_today().isoformat(), "count": 0}
    active_days = sum(1 for d in days_all if d["contributionCount"] > 0)

    monthly_map = {}
    for d in days_all:
        ym = d["date"][:7]
        monthly_map[ym] = monthly_map.get(ym, 0) + d["contributionCount"]
    monthly_list = [{"ym": k, "count": v} for k, v in sorted(monthly_map.items())[-12:]]

    weeks_52 = weeks_raw[-52:]
    weeks_compact = [[d["contributionCount"] for d in w["contributionDays"]] for w in weeks_52]
    week_months = [w["contributionDays"][0]["date"][:7] for w in weeks_52 if w["contributionDays"]]

    kvkk_node = next((r for r in public_nodes if r["name"] == "kvkk-ai-guard"), None)
    kvkk_ver = "v0.1.0"
    kvkk_stars = 0
    if kvkk_node:
        kvkk_stars = int(kvkk_node.get("stargazerCount", 0))
        if kvkk_node.get("latestRelease") and kvkk_node["latestRelease"].get("tagName"):
            kvkk_ver = kvkk_node["latestRelease"]["tagName"]

    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    telemetry = {
        "generated_utc": now_utc,
        "date_istanbul": istanbul_today().isoformat(),
        "public_repos": int(user["repositories"]["totalCount"]),
        "total_contributions": int(cal["totalContributions"]),
        "active_days": active_days,
        "current_streak": cur_streak,
        "longest_streak": best_streak,
        "busiest_day": {"date": busiest["date"], "count": int(busiest["contributionCount"])},
        "weeks": weeks_compact,
        "week_months": week_months,
        "monthly": monthly_list,
        "kvkk_ai_guard": {
            "version": kvkk_ver,
            "stars": kvkk_stars,
            "ci_matrix": "3 OS × 3 Py",
        },
    }
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(telemetry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK: updated {DATA_PATH} (contributions={telemetry['total_contributions']}, public_repos={telemetry['public_repos']})")


if __name__ == "__main__":
    main()
