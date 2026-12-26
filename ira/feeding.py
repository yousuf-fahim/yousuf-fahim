"""Turns a contribution calendar into Ira's mood. No drawing and no network here."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

DHAKA = timezone(timedelta(hours=6))
FULL_BOWL = 12  # commits that fill the bowl
STARVING_AFTER = 4  # days without a commit
TOO_MANY = 30  # commits in a day before she lies on the keyboard


@dataclass(frozen=True)
class Ira:
    mood: str  # fed, busy, waiting, starving or asleep
    phase: str  # dawn, day, dusk or night
    caption: str
    fill: float


def phase_of(hour):
    if 5 <= hour < 8:
        return "dawn"
    if 8 <= hour < 17:
        return "day"
    if 17 <= hour < 19:
        return "dusk"
    return "night"


def commits(count):
    return f"{count:,} commit" + ("" if count == 1 else "s")


def look_in_on_ira(days, now):
    """days maps date to contribution count; now is any timezone-aware datetime."""
    now = now.astimezone(DHAKA)
    today = now.date()
    phase = phase_of(now.hour)
    ate_today = days.get(today, 0)
    ate_yesterday = days.get(today - timedelta(days=1), 0)
    fed_on = max((d for d, n in days.items() if n and d <= today), default=None)
    idle = (today - fed_on).days if fed_on else None
    fill = min((ate_today or ate_yesterday / 2) / FULL_BOWL, 1.0)

    if now.hour < 7:
        if ate_yesterday or ate_today:
            meal = f"She had {commits(ate_yesterday or ate_today)} for dinner."
        else:
            meal = "She went to bed hungry."
        return Ira("asleep", phase, f"Ira is asleep. {meal}", fill)
    if ate_today >= TOO_MANY:
        # "She won't let me work."
        caption = f"Kaj korte dicchena :')\n{commits(ate_today)} is enough for one day."
        return Ira("busy", phase, caption, fill)
    if ate_today:
        return Ira("fed", phase, f"Ira has eaten {commits(ate_today)} today.", fill)
    if idle == 1:
        return Ira("waiting", phase, f"{commits(ate_yesterday)} yesterday. Ira would like today's.", fill)
    if idle is not None and idle < STARVING_AFTER:
        return Ira("waiting", phase, f"Nothing since {fed_on:%A}. Ira is looking at the bowl.", 0.0)
    gone = f"{idle} days" if idle else "A whole year"
    return Ira("starving", phase, f"{gone}. Ira has never been fed in her life.", 0.0)


def parse_calendar(payload):
    if payload.get("errors") or not (payload.get("data") or {}).get("user"):
        raise ValueError(f"GitHub returned no calendar: {payload.get('errors')}")
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return {
        date.fromisoformat(day["date"]): day["contributionCount"]
        for week in calendar["weeks"]
        for day in week["contributionDays"]
    }


def now():
    return datetime.now(timezone.utc)
