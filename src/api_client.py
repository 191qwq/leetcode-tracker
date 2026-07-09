"""LeetCode API client - fetches submission calendar and profile data via GraphQL."""

import json
from datetime import datetime
from typing import Optional

import requests

LEETCODE_CN_API = "https://leetcode.cn/graphql/noj-go/"
LEETCODE_GLOBAL_API = "https://leetcode.com/graphql/"

# LeetCode CN queries (uses /graphql/noj-go/ endpoint)
CALENDAR_QUERY_CN = """
query($userSlug: String!, $year: Int) {
  userCalendar(userSlug: $userSlug, year: $year) {
    activeYears
    streak
    submissionCalendar
  }
}
"""

RECENT_QUERY_CN = """
query($userSlug: String!) {
  recentACSubmissions(userSlug: $userSlug) {
    submissionId
    submitTime
    question {
      translatedTitle
      titleSlug
    }
  }
}
"""

# LeetCode Global queries (uses /graphql/ endpoint)
CALENDAR_QUERY_GLOBAL = """
query userProfileCalendar($username: String!, $year: Int) {
  userProfileCalendar(username: $username, year: $year) {
    activeYears
    streak
    totalAcQuestions
    totalAcSubmissions
    submissionCalendar
  }
}
"""

RECENT_QUERY_GLOBAL = """
query recentAcSubmissions($username: String!, $limit: Int!) {
  recentAcSubmissions(username: $username, limit: $limit) {
    id
    title
    titleSlug
    timestamp
  }
}
"""


class LeetCodeClient:
    """Client for fetching LeetCode user data."""

    def __init__(self, username: str, use_cn: bool = True):
        self.username = username
        self.use_cn = use_cn
        self.api_url = LEETCODE_CN_API if use_cn else LEETCODE_GLOBAL_API
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "LeetCodeTracker/1.0",
        })

    def _query(self, query: str, variables: dict) -> Optional[dict]:
        payload = {"query": query, "variables": variables}
        try:
            resp = self.session.post(self.api_url, json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if "errors" in data:
                for err in data["errors"]:
                    print(f"GraphQL error: {err.get('message', '')}")
                return None
            return data.get("data")
        except requests.RequestException as e:
            print(f"Request failed: {e}")
            return None

    def get_calendar(self, year: Optional[int] = None) -> dict:
        if self.use_cn:
            return self._get_calendar_cn(year)
        return self._get_calendar_global(year)

    def _get_calendar_cn(self, year: Optional[int] = None) -> dict:
        data = self._query(CALENDAR_QUERY_CN, {"userSlug": self.username, "year": year})
        if not data or "userCalendar" not in data:
            return self._empty_calendar()
        cal_data = data["userCalendar"]
        raw_calendar = cal_data.get("submissionCalendar", "{}")
        try:
            parsed = json.loads(raw_calendar) if isinstance(raw_calendar, str) else raw_calendar
            calendar = {}
            for ts, count in parsed.items():
                date_str = datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d")
                calendar[date_str] = int(count)
        except (json.JSONDecodeError, ValueError):
            calendar = {}
        total = sum(calendar.values())
        return {
            "active_years": cal_data.get("activeYears", []),
            "streak": cal_data.get("streak", 0),
            "total_ac_questions": total,
            "total_ac_submissions": total,
            "calendar": calendar,
        }

    def _get_calendar_global(self, year: Optional[int] = None) -> dict:
        data = self._query(CALENDAR_QUERY_GLOBAL, {"username": self.username, "year": year})
        if not data or "userProfileCalendar" not in data:
            return self._empty_calendar()
        cal_data = data["userProfileCalendar"]
        raw_calendar = cal_data.get("submissionCalendar", "{}")
        try:
            parsed = json.loads(raw_calendar) if isinstance(raw_calendar, str) else raw_calendar
            calendar = {}
            for ts, count in parsed.items():
                date_str = datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d")
                calendar[date_str] = int(count)
        except (json.JSONDecodeError, ValueError):
            calendar = {}
        return {
            "active_years": cal_data.get("activeYears", []),
            "streak": cal_data.get("streak", 0),
            "total_ac_questions": cal_data.get("totalAcQuestions", 0),
            "total_ac_submissions": cal_data.get("totalAcSubmissions", 0),
            "calendar": calendar,
        }

    def get_recent_submissions(self, limit: int = 10) -> list:
        if self.use_cn:
            return self._get_recent_cn()
        return self._get_recent_global(limit)

    def _get_recent_cn(self) -> list:
        data = self._query(RECENT_QUERY_CN, {"userSlug": self.username})
        if not data or "recentACSubmissions" not in data:
            return []
        submissions = []
        for sub in data["recentACSubmissions"]:
            q = sub.get("question", {})
            title = q.get("translatedTitle") or q.get("titleSlug", "Unknown")
            ts = int(sub.get("submitTime", 0))
            submissions.append({
                "id": sub.get("submissionId", ""),
                "title": title,
                "title_slug": q.get("titleSlug", ""),
                "timestamp": ts,
                "date": datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M") if ts else "N/A",
            })
        return submissions

    def _get_recent_global(self, limit: int = 10) -> list:
        data = self._query(RECENT_QUERY_GLOBAL, {"username": self.username, "limit": limit})
        if not data or "recentAcSubmissions" not in data:
            return []
        submissions = []
        for sub in data["recentAcSubmissions"]:
            ts = int(sub.get("timestamp", 0))
            submissions.append({
                "id": sub.get("id", ""),
                "title": sub.get("title", "Unknown"),
                "title_slug": sub.get("titleSlug", ""),
                "timestamp": ts,
                "date": datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M") if ts else "N/A",
            })
        return submissions

    def get_all_calendars(self) -> dict:
        base = self.get_calendar()
        active_years = base.get("active_years", [])
        current_year = datetime.now().year
        if current_year not in active_years:
            active_years.append(current_year)
        merged_calendar = base.get("calendar", {})
        for year in active_years:
            if year == current_year:
                continue
            year_data = self.get_calendar(year)
            merged_calendar.update(year_data.get("calendar", {}))
        return {
            "calendar": merged_calendar,
            "streak": base.get("streak", 0),
            "total_ac_questions": base.get("total_ac_questions", 0),
        }

    @staticmethod
    def _empty_calendar() -> dict:
        return {
            "active_years": [],
            "streak": 0,
            "total_ac_questions": 0,
            "total_ac_submissions": 0,
            "calendar": {},
        }