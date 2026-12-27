"""Turns a contribution calendar into Ira's mood and what she is up to. No drawing here."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from math import acos, cos, degrees, pi, radians, sin

from .weather import Weather

DHAKA = timezone(timedelta(hours=6))
LATITUDE, LONGITUDE = 23.81, 90.41
FULL_BOWL = 12  # commits that fill the bowl
STARVING_AFTER = 4  # days without a commit
TOO_MANY = 30  # commits in a day before she starts lying on the keyboard


@dataclass(frozen=True)
class Ira:
    mood: str  # fed, busy, waiting, starving or asleep
    activity: str  # one of the scenes in scenes/
    phase: str  # dawn, day, dusk or night
    hour: int  # in Dhaka
    caption: str
    fill: float


# What she might say while she does each thing. {n} is "12 commits", {day} the last
# day she was fed. Every line has to fit the sill: two lines at most.
CAPTIONS = {
    "eating": (
        "Ira has eaten {n} today.",
        "{n} so far. Ira is still chewing.",
        "Khub moja! Ira rates {n} five stars.",
        "Ira ate {n} and denies everything.",
    ),
    "grooming": (
        "{n} eaten. Now Ira must be beautiful.",
        "Ira washes her paws after every meal. Today: {n}.",
        "Bath time. {n} is a messy dinner.",
        "Ira is busy being pretty. You may keep working.",
    ),
    "playing": (
        "{n} of energy. The butterfly is in trouble.",
        "Ira nearly had it that time.",
        "Ira does not miss. She was only practising.",
        "Dhorte parle na! The butterfly wins again.",
    ),
    "napping": (
        "{n} eaten. Ira has earned this nap.",
        "Ira is not asleep. She is reviewing {n}.",
        "Bhaat ghum. Please commit quietly.",
        "Do not disturb. Ira is full of {n}.",
    ),
    "birds": (
        "Pakhi! Ira has stopped listening to you.",
        "{n} eaten, but Ira still has room for a bird.",
        "Ira is only looking. The birds do not believe her.",
        "Bird TV is on. Ira has seen this episode.",
    ),
    "rain": (
        "Brishti! Ira is counting the raindrops.",
        "Ira is glad she lives on this side of the glass.",
        "{n} eaten, and now it rains. A perfect day.",
    ),
    "gecko": (
        "Ira and the tiktiki are having a staring contest.",
        "There is a tiktiki on the window. Ira is handling it.",
        "{n} eaten. The tiktiki would make a nice dessert.",
    ),
    "fog": (
        "Ira is checking that Dhaka is still there.",
        "{n} eaten. Outside, Ira sees nothing suspicious.",
    ),
    "waiting": (
        "{n} yesterday. Ira would like today's.",
        "Ektu commit dao na. Ira is asking nicely.",
        "Ira ate yesterday. That was yesterday.",
        "Khabar koi? Ira has checked the bowl twice.",
    ),
    "still waiting": (
        "Nothing since {day}. Ira is looking at the bowl.",
        "Ira remembers {day}. There was food on {day}.",
        "Ira has started to look at the houseplants.",
        "Khide peyeche. Nothing since {day}.",
    ),
    "starving": (
        "{gone}. Ira has never been fed in her life.",
        "{gone}. Ira is telling the neighbours.",
        "{gone}. Even one small commit would do.",
        "{gone}. Ira is writing her will. You are not in it.",
    ),
    "asleep": (
        "Ira is asleep. She had {n} for dinner.",
        "Shhh. Ira ghumacche. {n} was a lot.",
        "Ira is dreaming about tomorrow's commits.",
        "Go to bed. Ira did, after {n}.",
    ),
    "asleep hungry": (
        "Ira is asleep. She went to bed hungry.",
        "Ira ghumacche. She is dreaming of food.",
    ),
    "busy": (  # "she won't let me work"
        "Kaj korte dicchena :')\n{n} is enough for one day.",
        "{n}? Ar na. Ira is the keyboard now.",
        "Ira has reviewed {n} and closed the laptop.",
        "Kaj korte dicchena :')\nIra typed the last one herself.",
    ),
}


def sun_times(day):
    """Sunrise and sunset in Dhaka, in hours after midnight, good to a few minutes."""
    n = day.timetuple().tm_yday
    tilt = radians(-23.44 * cos(2 * pi * (n + 10) / 365))
    b = 2 * pi * (n - 81) / 364
    clock_error = (9.87 * sin(2 * b) - 7.53 * cos(b) - 1.5 * sin(b)) / 60
    noon = 12 + 6 - LONGITUDE / 15 - clock_error
    lat = radians(LATITUDE)
    half_day = degrees(acos((sin(radians(-0.833)) - sin(lat) * sin(tilt)) / (cos(lat) * cos(tilt)))) / 15
    return noon - half_day, noon + half_day


def phase_of(now):
    """now is a datetime in Dhaka."""
    sunrise, sunset = sun_times(now.date())
    hour = now.hour + now.minute / 60
    if sunrise - 0.5 <= hour < sunrise + 1:
        return "dawn"
    if sunrise + 1 <= hour < sunset - 0.75:
        return "day"
    if sunset - 0.75 <= hour < sunset + 0.5:
        return "dusk"
    return "night"


def commits(count):
    return f"{count:,} commit" + ("" if count == 1 else "s")


# Her day, one activity an hour, each with what she does when she can't: no naps after
# dark, no butterfly in the wet, no keyboard until there are too many commits. In this
# order no activity can follow itself, even when the light or the weather changes.
ROUTINE = (
    ("eating", "eating"),
    ("napping", "watching"),
    ("grooming", "grooming"),
    ("playing", "eating"),
    ("watching", "watching"),
    ("keyboard", "grooming"),
)


def activity_for(turn, phase, kind, busy):
    wish, instead = ROUTINE[turn % len(ROUTINE)]
    possible = {
        "napping": phase != "night",
        "playing": phase != "night" and kind in ("clear", "cloudy"),
        "keyboard": busy,
    }
    return wish if possible.get(wish, True) else instead


def outside(phase, kind):
    """What there is to see through the window."""
    if kind in ("rain", "storm"):
        return "rain"
    if kind == "fog":
        return "fog"
    return "gecko" if phase == "night" else "birds"


def look_in_on_ira(days, now, weather=Weather()):
    """days maps date to contribution count; now is any timezone-aware datetime."""
    now = now.astimezone(DHAKA)
    today = now.date()
    phase = phase_of(now)
    # Goes up by one every hour, and by 7 from day to day, so that she neither
    # repeats herself hour after hour nor keeps a fixed timetable.
    turn = today.toordinal() * 7 + now.hour
    ate_today = days.get(today, 0)
    ate_yesterday = days.get(today - timedelta(days=1), 0)
    fed_on = max((d for d, n in days.items() if n and d <= today), default=None)
    idle = (today - fed_on).days if fed_on else None
    fill = min((ate_today or ate_yesterday / 2) / FULL_BOWL, 1.0)
    meal = ate_today

    if now.hour < 7:
        mood, activity = "asleep", "sleeping"
        meal = ate_yesterday or ate_today
        topic = "asleep" if meal else "asleep hungry"
    elif ate_today:
        activity = activity_for(turn, phase, weather.kind, ate_today >= TOO_MANY)
        mood = topic = "busy" if activity == "keyboard" else "fed"
        if mood == "fed":
            topic = outside(phase, weather.kind) if activity == "watching" else activity
        # Stand-ins repeat an activity within the cycle, so give them another line.
        turn = turn // len(ROUTINE) + 2 * (activity != ROUTINE[turn % len(ROUTINE)][0])
    elif idle is not None and idle < STARVING_AFTER:
        mood, activity = "waiting", "sitting"
        meal = ate_yesterday
        topic = "waiting" if idle == 1 else "still waiting"
    else:
        mood, activity, topic = "starving", "crying", "starving"

    lines = CAPTIONS[topic]
    caption = lines[turn % len(lines)].format(
        n=commits(meal),
        day=f"{fed_on:%A}" if fed_on else "",
        gone=f"{idle} days" if idle else "A whole year",
    )
    return Ira(mood, activity, phase, now.hour, caption, fill)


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
