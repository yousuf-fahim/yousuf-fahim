import unittest
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from ira.feeding import DHAKA, look_in_on_ira, parse_calendar, phase_of
from ira.pixels import FONT, text_width, to_paths, wrap
from ira.scene import MOODS, PALETTES, render
from ira.weather import Weather, fetch_weather, parse_weather

TODAY = date(2026, 12, 27)  # a Sunday
NOON = datetime(2026, 12, 27, 12, tzinfo=DHAKA)


def ate(**days_ago):
    return {TODAY - timedelta(days=int(k[1:])): n for k, n in days_ago.items()}


class Mood(unittest.TestCase):
    def test_fed_today(self):
        ira = look_in_on_ira(ate(d0=12), NOON)
        self.assertEqual((ira.mood, ira.fill), ("fed", 1.0))
        self.assertIn("12 commits today", ira.caption)

    def test_too_many_commits_and_she_takes_the_keyboard(self):
        self.assertEqual(look_in_on_ira(ate(d0=29), NOON).mood, "fed")
        ira = look_in_on_ira(ate(d0=30), NOON)
        self.assertEqual(ira.mood, "busy")
        self.assertIn("Kaj korte dicchena", ira.caption)

    def test_one_commit_is_singular(self):
        self.assertIn("1 commit today", look_in_on_ira(ate(d0=1), NOON).caption)

    def test_waiting_after_yesterday(self):
        self.assertEqual(look_in_on_ira(ate(d0=0, d1=5), NOON).mood, "waiting")

    def test_waiting_names_the_last_day(self):
        ira = look_in_on_ira(ate(d2=5), NOON)
        self.assertEqual((ira.mood, ira.fill), ("waiting", 0.0))
        self.assertIn("since Friday", ira.caption)

    def test_starving_starts_on_the_fourth_day(self):
        self.assertEqual(look_in_on_ira(ate(d3=5), NOON).mood, "waiting")
        ira = look_in_on_ira(ate(d4=5), NOON)
        self.assertEqual(ira.mood, "starving")
        self.assertTrue(ira.caption.startswith("4 days."))

    def test_empty_calendar(self):
        self.assertEqual(look_in_on_ira({}, NOON).mood, "starving")

    def test_asleep_uses_dhaka_time(self):
        late_evening_utc = datetime(2026, 12, 26, 21, tzinfo=timezone.utc)  # 03:00 in Dhaka
        ira = look_in_on_ira(ate(d1=23), late_evening_utc)
        self.assertEqual((ira.mood, ira.phase), ("asleep", "night"))
        self.assertIn("23 commits", ira.caption)

    def test_every_hour_has_a_palette(self):
        self.assertEqual({phase_of(h) for h in range(24)}, set(PALETTES))


class Calendar(unittest.TestCase):
    def test_parses(self):
        weeks = [{"contributionDays": [{"date": "2026-12-27", "contributionCount": 3}]}]
        payload = {"data": {"user": {"contributionsCollection": {"contributionCalendar": {"weeks": weeks}}}}}
        self.assertEqual(parse_calendar(payload), {TODAY: 3})

    def test_api_error_is_not_an_empty_bowl(self):
        with self.assertRaises(ValueError):
            parse_calendar({"errors": [{"message": "rate limited"}], "data": None})


class Drawing(unittest.TestCase):
    def test_every_scene_is_safe_valid_svg(self):
        for mood in MOODS:
            for phase in PALETTES:
                with self.subTest(mood=mood, phase=phase):
                    svg = render(mood, phase, "a < b & c", 0.5)
                    ET.fromstring(svg)
                    self.assertNotIn("<script", svg)
                    self.assertNotIn("nan", svg)


class Sky(unittest.TestCase):
    def test_weather_codes(self):
        expected = {0: "clear", 2: "cloudy", 3: "overcast", 45: "fog", 53: "rain", 65: "rain", 81: "rain", 95: "storm"}
        for code, kind in expected.items():
            with self.subTest(code=code):
                self.assertEqual(parse_weather({"current": {"weather_code": code, "temperature_2m": 24.6}}).kind, kind)

    def test_label(self):
        weather = parse_weather({"current": {"weather_code": 61, "temperature_2m": 24.6}})
        self.assertEqual(weather.label, "25°C in Dhaka, rain")

    def test_ira_survives_a_broken_forecast(self):
        with patch("urllib.request.urlopen", side_effect=OSError("down")):
            self.assertEqual(fetch_weather(), Weather())

    def test_every_weather_draws(self):
        for kind in ("clear", "cloudy", "overcast", "fog", "rain", "storm"):
            for phase in PALETTES:
                with self.subTest(kind=kind, phase=phase):
                    ET.fromstring(render("fed", phase, "x", 1, Weather(kind, "<25°C>")))

    def test_the_butterfly_stays_home_in_bad_weather_and_at_night(self):
        self.assertIn('class="fly"', render("fed", "day", "x", 1, Weather("clear")))
        self.assertNotIn('class="fly"', render("fed", "day", "x", 1, Weather("rain")))
        self.assertNotIn('class="fly"', render("fed", "night", "x", 1, Weather("clear")))


class Pixels(unittest.TestCase):
    def test_rows_are_merged(self):
        self.assertEqual(to_paths({(0, 0): "#fff", (1, 0): "#fff"}).count("M"), 1)
        self.assertEqual(to_paths({(0, 0): "#fff", (2, 0): "#fff"}).count("M"), 2)

    def test_font_can_spell_everything_she_says(self):
        days = [ate(d0=n) for n in (1, 38)] + [ate(d1=5), ate(d4=5), {}]
        days += [{TODAY - timedelta(days=2 + n): 5} for n in range(2)]
        words = "".join(look_in_on_ira(d, NOON.replace(hour=h)).caption for d in days for h in (3, 12))
        words += "Monday Tuesday Wednesday Thursday Friday Saturday Sunday 0123456789 -7"
        for code in (0, 2, 3, 45, 53, 61, 65, 95):
            words += parse_weather({"current": {"weather_code": code, "temperature_2m": 24.6}}).label
        self.assertEqual({c for c in words if not c.isspace()} - set(FONT), set())

    def test_wrapping(self):
        lines = wrap("one two three four five", 40)
        self.assertGreater(len(lines), 1)
        self.assertTrue(all(text_width(line) <= 40 for line in lines))
        self.assertEqual(wrap("a\nb", 100), ["a", "b"])

    def test_drawing_is_repeatable(self):
        self.assertEqual(render("fed", "day", "x", 1), render("fed", "day", "x", 1))


if __name__ == "__main__":
    unittest.main()
