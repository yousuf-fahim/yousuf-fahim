"""The weather outside Ira's window, from Open-Meteo (free, no key, CC BY 4.0)."""

import json
import urllib.request
from dataclasses import dataclass

URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=23.81&longitude=90.41&current=temperature_2m,weather_code"
)


@dataclass(frozen=True)
class Weather:
    kind: str = "clear"  # clear, cloudy, overcast, fog, rain or storm
    label: str = ""


def parse_weather(payload):
    """Weather codes are the WMO ones listed at https://open-meteo.com/en/docs."""
    code = payload["current"]["weather_code"]
    if code >= 95:
        kind, words = "storm", "thunderstorm"
    elif code in (51, 53, 55, 56, 57):
        kind, words = "rain", "drizzle"
    elif code in (61, 63, 65, 66, 67, 80, 81, 82):
        kind, words = "rain", "heavy rain" if code in (65, 67, 82) else "rain"
    elif code in (45, 48):
        kind, words = "fog", "fog"
    elif code <= 1:
        kind, words = "clear", "clear"
    elif code == 2:
        kind, words = "cloudy", "some clouds"
    else:
        kind, words = "overcast", "overcast"
    return Weather(kind, f"{payload['current']['temperature_2m']:.0f}°C in Dhaka, {words}")


def fetch_weather():
    """A missing forecast should never cost Ira her window, so fall back to clear."""
    try:
        with urllib.request.urlopen(URL, timeout=15) as response:
            return parse_weather(json.load(response))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"No weather: {error!r}")
        return Weather()
