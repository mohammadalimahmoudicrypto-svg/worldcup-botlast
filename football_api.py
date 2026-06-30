import httpx
from datetime import datetime, timedelta, timezone
from typing import Optional

BASE_URL = "https://api.football-data.org/v4"


def _headers(api_key: str) -> dict:
    return {"X-Auth-Token": api_key}


def team_name(team: dict) -> str:
    return team.get("shortName") or team.get("name") or "TBD"


def parse_utc(date_str: str) -> datetime:
    return datetime.fromisoformat(date_str.replace("Z", "+00:00")).astimezone(timezone.utc)


def is_knockout_stage(match: dict) -> bool:
    return match.get("stage", "GROUP_STAGE") != "GROUP_STAGE"


def get_advancing_team(score: dict) -> Optional[int]:
    """Returns 1 (home advances) or 2 (away advances), or None if undetermined."""
    ft = score.get("fullTime") or {}
    h, a = ft.get("home"), ft.get("away")
    if h is None or a is None:
        return None
    if h > a:
        return 1
    if a > h:
        return 2
    # Draw after 90 min — check extra time
    et = score.get("extraTime") or {}
    eth, eta = et.get("home"), et.get("away")
    if eth is not None and eta is not None:
        if eth > eta:
            return 1
        if eta > eth:
            return 2
    # Check penalties
    pen = score.get("penalties") or {}
    ph, pa = pen.get("home"), pen.get("away")
    if ph is not None and pa is not None:
        if ph > pa:
            return 1
        if pa > ph:
            return 2
    return None


async def fetch_scheduled(api_key: str, competition: str) -> list[dict]:
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{BASE_URL}/competitions/{competition}/matches",
            headers=_headers(api_key),
            params={"status": "SCHEDULED,TIMED"},
            timeout=15.0,
        )
        resp.raise_for_status()
        return resp.json().get("matches", [])


async def fetch_recent_finished(api_key: str, competition: str, days_back: int = 7) -> list[dict]:
    now = datetime.now(timezone.utc)
    date_from = (now - timedelta(days=days_back)).strftime("%Y-%m-%d")
    date_to = (now + timedelta(days=1)).strftime("%Y-%m-%d")

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{BASE_URL}/competitions/{competition}/matches",
            headers=_headers(api_key),
            params={"status": "FINISHED", "dateFrom": date_from, "dateTo": date_to},
            timeout=15.0,
        )
        resp.raise_for_status()
        return resp.json().get("matches", [])
