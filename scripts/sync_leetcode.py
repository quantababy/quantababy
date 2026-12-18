#!/usr/bin/env python3
"""Fetch live LeetCode stats for prabhat_4884 and regenerate assets/leetcode-stats.svg."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import re
import urllib.request
import xml.etree.ElementTree as ET

USERNAME = "prabhat_4884"
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_PATH = os.path.join(ROOT_DIR, "assets", "leetcode-stats.svg")
README_PATH = os.path.join(ROOT_DIR, "README.md")

GRAPHQL_QUERY = """
query getUserProfile($username: String!) {
  allQuestionsCount {
    difficulty
    count
  }
  matchedUser(username: $username) {
    username
    profile {
      ranking
    }
    submitStats: submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
      }
    }
  }
  userContestRanking(username: $username) {
    attendedContestsCount
    rating
    globalRanking
    totalParticipants
    topPercentage
  }
  userContestRankingHistory(username: $username) {
    attended
    rating
    contest {
      startTime
    }
  }
}
"""


def fetch_leetcode_data(username: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"username": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        parsed = json.loads(resp.read().decode("utf-8"))
    if "errors" in parsed or not parsed.get("data", {}).get("matchedUser"):
        raise RuntimeError(f"Unexpected LeetCode GraphQL response: {parsed}")
    return parsed["data"]


def build_svg(data: dict) -> str:
    totals = {item["difficulty"]: int(item["count"]) for item in data["allQuestionsCount"]}
    solved = {
        item["difficulty"]: int(item["count"])
        for item in data["matchedUser"]["submitStats"]["acSubmissionNum"]
    }

    total_solved = solved.get("All", 0)
    total_all = max(totals.get("All", 1), 1)
    easy_s, easy_t = solved.get("Easy", 0), max(totals.get("Easy", 1), 1)
    med_s, med_t = solved.get("Medium", 0), max(totals.get("Medium", 1), 1)
    hard_s, hard_t = solved.get("Hard", 0), max(totals.get("Hard", 1), 1)

    profile_rank = int(data["matchedUser"]["profile"].get("ranking") or 0)

    contest = data.get("userContestRanking") or {}
    cur_rating = round(float(contest.get("rating") or 1500))
    contest_global_rank = int(contest.get("globalRanking") or 0)
    total_participants = int(contest.get("totalParticipants") or 0)
    top_pct = float(contest.get("topPercentage") or 0.0)

    history = [
        h for h in (data.get("userContestRankingHistory") or [])
        if h.get("attended") and h.get("rating") is not None
    ]
    ratings = [float(h["rating"]) for h in history] if history else [float(cur_rating)]
    highest_rating = round(max(ratings + [float(cur_rating)]))

    # Circle arc math (r=36 -> circumference ~226.19)
    circ = 2 * math.pi * 36.0
    arc_len = max(18.0, min(circ - 8.0, circ * (total_solved / total_all)))
    arc_lo = max(14.0, arc_len - 5.0)
    arc_hi = min(circ - 4.0, arc_len + 8.0)

    # Progress bar widths (max 316px)
    easy_w = max(8.0, min(316.0, 316.0 * (easy_s / easy_t)))
    med_w = max(8.0, min(316.0, 316.0 * (med_s / med_t)))
    hard_w = max(8.0, min(316.0, 316.0 * (hard_s / hard_t)))

    # Contest curve coordinates within x=[56..470], y=[241..286]
    min_r = min(ratings)
    max_r = max(ratings)
    y_lo = math.floor(min_r / 100.0) * 100
    y_hi = math.ceil(max_r / 100.0) * 100
    if y_hi <= y_lo:
        y_hi = y_lo + 100

    x_start, x_end = 56.0, 470.0
    y_top, y_bottom = 238.0, 286.0

    pts = []
    if len(history) >= 2:
        t0 = history[0]["contest"]["startTime"]
        t1 = history[-1]["contest"]["startTime"]
        span = max(t1 - t0, 1)
        for h in history:
            t = h["contest"]["startTime"]
            r = float(h["rating"])
            px = x_start + ((t - t0) / span) * (x_end - x_start)
            py = y_bottom - ((r - y_lo) / (y_hi - y_lo)) * (y_bottom - y_top)
            pts.append((px, py, r))
    else:
        r = ratings[0]
        py = y_bottom - ((r - y_lo) / (y_hi - y_lo)) * (y_bottom - y_top)
        pts = [(x_start, py, r), (x_end, py, r)]

    line_d = " ".join(
        f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}" for i, (px, py, _) in enumerate(pts)
    )
    area_d = f"{line_d} L {pts[-1][0]:.1f} {y_bottom:.1f} L {pts[0][0]:.1f} {y_bottom:.1f} Z"
    peak_x, peak_y, _ = max(pts, key=lambda p: p[2])

    if len(history) >= 2:
        d0 = dt.datetime.fromtimestamp(history[0]["contest"]["startTime"], tz=dt.timezone.utc)
        d1 = dt.datetime.fromtimestamp(history[-1]["contest"]["startTime"], tz=dt.timezone.utc)
        label_start = f"{d0.year}/{d0.month}"
        label_end = f"{d1.year}/{d1.month}"
    else:
        now = dt.datetime.now(dt.timezone.utc)
        label_start = f"{now.year}/{now.month}"
        label_end = label_start

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 320" width="100%" height="100%">
  <defs>
    <linearGradient id="lcBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070a14" />
      <stop offset="55%" stop-color="#0c1222" />
      <stop offset="100%" stop-color="#120d1d" />
    </linearGradient>

    <linearGradient id="lcArc" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f59e0b" />
      <stop offset="100%" stop-color="#e08e6d" />
    </linearGradient>

    <linearGradient id="lcChartFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.28" />
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0" />
    </linearGradient>

    <filter id="lcGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>

    <clipPath id="lcClip">
      <rect x="0" y="0" width="500" height="320" rx="14" />
    </clipPath>
  </defs>

  <g clip-path="url(#lcClip)">
    <rect width="500" height="320" fill="url(#lcBg)" />

    <!-- Header -->
    <g transform="translate(24, 24)">
      <rect x="0" y="0" width="26" height="22" rx="6" fill="#27190b" stroke="#f59e0b" stroke-width="1.2" />
      <text x="13" y="15" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" font-weight="800" fill="#f59e0b">LC</text>
      <text x="36" y="16" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="16" font-weight="700" fill="#f8fafc">{USERNAME}</text>
      <text x="452" y="16" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13.5" font-weight="700" fill="#94a3b8">#{profile_rank}</text>
    </g>

    <!-- Animated Circular Progress Ring ({total_solved} Solved) -->
    <g transform="translate(88, 108)">
      <circle cx="0" cy="0" r="36" fill="none" stroke="#1e293b" stroke-width="6" />
      <circle cx="0" cy="0" r="36" fill="none" stroke="url(#lcArc)" stroke-width="6" stroke-linecap="round"
        stroke-dasharray="{arc_len:.1f} {circ - arc_len:.1f}" transform="rotate(-90)" filter="url(#lcGlow)">
        <animate attributeName="stroke-dasharray" values="{arc_lo:.1f} {circ - arc_lo:.1f};{arc_hi:.1f} {circ - arc_hi:.1f};{arc_lo:.1f} {circ - arc_lo:.1f}" dur="4s" repeatCount="indefinite" />
      </circle>
      <circle r="3.2" fill="#f59e0b" filter="url(#lcGlow)">
        <animateMotion dur="6s" repeatCount="indefinite" path="M 0 -43 A 43 43 0 1 1 -0.1 -43 Z" />
      </circle>
      <text x="0" y="6" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="22" font-weight="800" fill="#f8fafc">{total_solved}</text>
    </g>

    <!-- Difficulty Progress Bars -->
    <g transform="translate(158, 72)" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12">
      <!-- Easy -->
      <text x="0" y="10" fill="#cbd5e1" font-weight="600">Easy</text>
      <text x="316" y="10" text-anchor="end" fill="#94a3b8"><tspan fill="#f8fafc" font-weight="700">{easy_s}</tspan> / {easy_t}</text>
      <rect x="0" y="17" width="316" height="5" rx="2.5" fill="#1e293b" />
      <rect x="0" y="17" width="{easy_w:.1f}" height="5" rx="2.5" fill="#22c55e">
        <animate attributeName="width" values="10;{easy_w:.1f};{easy_w:.1f}" dur="2.2s" repeatCount="1" fill="freeze" />
        <animate attributeName="opacity" values="0.85;1;0.85" dur="3.2s" repeatCount="indefinite" />
      </rect>

      <!-- Medium -->
      <text x="0" y="42" fill="#cbd5e1" font-weight="600">Medium</text>
      <text x="316" y="42" text-anchor="end" fill="#94a3b8"><tspan fill="#f8fafc" font-weight="700">{med_s}</tspan> / {med_t}</text>
      <rect x="0" y="49" width="316" height="5" rx="2.5" fill="#1e293b" />
      <rect x="0" y="49" width="{med_w:.1f}" height="5" rx="2.5" fill="#f59e0b">
        <animate attributeName="width" values="16;{med_w:.1f};{med_w:.1f}" dur="2.4s" repeatCount="1" fill="freeze" />
        <animate attributeName="opacity" values="0.85;1;0.85" dur="3.2s" begin="0.6s" repeatCount="indefinite" />
      </rect>

      <!-- Hard -->
      <text x="0" y="74" fill="#cbd5e1" font-weight="600">Hard</text>
      <text x="316" y="74" text-anchor="end" fill="#94a3b8"><tspan fill="#f8fafc" font-weight="700">{hard_s}</tspan> / {hard_t}</text>
      <rect x="0" y="81" width="316" height="5" rx="2.5" fill="#1e293b" />
      <rect x="0" y="81" width="{hard_w:.1f}" height="5" rx="2.5" fill="#ef4444">
        <animate attributeName="width" values="10;{hard_w:.1f};{hard_w:.1f}" dur="2.6s" repeatCount="1" fill="freeze" />
        <animate attributeName="opacity" values="0.85;1;0.85" dur="3.2s" begin="1.2s" repeatCount="indefinite" />
      </rect>
    </g>

    <!-- Divider -->
    <line x1="24" y1="176" x2="476" y2="176" stroke="#1e293b" stroke-width="1" />

    <!-- Contest Metrics -->
    <g transform="translate(24, 198)" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
      <text x="0" y="0" font-size="11" fill="#94a3b8">Contest Rating</text>
      <text x="0" y="25" font-size="22" font-weight="800" fill="#f8fafc">{cur_rating}</text>

      <text x="150" y="0" font-size="11" fill="#94a3b8">Highest Rating</text>
      <text x="150" y="25" font-size="22" font-weight="800" fill="#f59e0b">{highest_rating}</text>

      <text x="452" y="0" text-anchor="end" font-size="10.5" fill="#94a3b8">{contest_global_rank} / {total_participants}</text>
      <text x="452" y="25" text-anchor="end" font-size="22" font-weight="800" fill="#a78bfa">{top_pct:.2f}%</text>
    </g>

    <!-- Animated Contest Rating Curve -->
    <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="9.5" fill="#64748b">
      <line x1="56" y1="{y_top:.0f}" x2="474" y2="{y_top:.0f}" stroke="#1e293b" stroke-width="1" stroke-dasharray="3 4" />
      <line x1="56" y1="{y_bottom:.0f}" x2="474" y2="{y_bottom:.0f}" stroke="#1e293b" stroke-width="1" />
      <text x="24" y="{y_top + 3:.0f}">{y_hi}</text>
      <text x="24" y="{y_bottom + 3:.0f}">{y_lo}</text>
      <text x="56" y="304">{label_start}</text>
      <text x="474" y="304" text-anchor="end">{label_end}</text>

      <!-- Area under curve -->
      <path d="{area_d}" fill="url(#lcChartFill)" />

      <!-- Rating curve -->
      <path d="{line_d}" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linejoin="round" filter="url(#lcGlow)" />

      <!-- Peak pulse -->
      <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="3.5" fill="#f59e0b">
        <animate attributeName="r" values="3;5.5;3" dur="2s" repeatCount="indefinite" />
        <animate attributeName="opacity" values="1;0.5;1" dur="2s" repeatCount="indefinite" />
      </circle>

      <!-- Moving tracer dot along the rating trajectory -->
      <circle r="3.5" fill="#f8fafc" filter="url(#lcGlow)">
        <animateMotion dur="4.5s" repeatCount="indefinite" path="{line_d}" />
      </circle>
    </g>

    <rect x="1" y="1" width="498" height="318" rx="13" fill="none" stroke="#1e293b" stroke-width="1.5" />
  </g>
</svg>
'''
    ET.fromstring(svg)
    return svg


def update_readme_cache_buster(svg_text: str) -> None:
    if not os.path.exists(README_PATH):
        return
    digest = hashlib.sha1(svg_text.encode("utf-8")).hexdigest()[:8]
    readme = open(README_PATH, encoding="utf-8").read()
    updated = re.sub(
        r"(\./assets/leetcode-stats\.svg)(?:\?v=[A-Za-z0-9_-]+)?",
        rf"\1?v={digest}",
        readme,
    )
    if updated != readme:
        open(README_PATH, "w", encoding="utf-8").write(updated)


def main() -> None:
    data = fetch_leetcode_data(USERNAME)
    svg_text = build_svg(data)
    with open(SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg_text)
    update_readme_cache_buster(svg_text)
    solved = next(
        i["count"] for i in data["matchedUser"]["submitStats"]["acSubmissionNum"] if i["difficulty"] == "All"
    )
    print(f"Synced LeetCode stats for {USERNAME}: {solved} solved")


if __name__ == "__main__":
    main()
