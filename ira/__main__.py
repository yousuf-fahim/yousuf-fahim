"""Usage: GITHUB_TOKEN=... python -m ira <login> <output.svg>"""

import json
import os
import sys
import urllib.request
from pathlib import Path

from .feeding import look_in_on_ira, now, parse_calendar
from .scene import render
from .weather import fetch_weather

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(login, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "ira-windowsill"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return parse_calendar(json.load(response))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    login, output = sys.argv[1], Path(sys.argv[2])
    ira = look_in_on_ira(fetch(login, os.environ["GITHUB_TOKEN"]), now())
    weather = fetch_weather()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(ira.mood, ira.phase, ira.caption, ira.fill, weather), encoding="utf-8")
    print(ira, weather)


if __name__ == "__main__":
    main()
