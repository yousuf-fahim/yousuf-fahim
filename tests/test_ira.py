import re
import unittest
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from ira.feeding import CAPTIONS, DHAKA, ROUTINE, Ira, activity_for, commits, look_in_on_ira, parse_calendar, phase_of
from ira.pixels import FONT, text_width, to_paths, wrap
from ira.scene import PALETTES, SCENES, render
from ira.weather import Weather, fetch_weather, parse_weather

TODAY = date(2026, 12, 27)  # a Sunday
NOON = datetime(2026, 12, 27, 12, tzinfo=DHAKA)


def ate(**days_ago):
    return {TODAY - timedelta(days=int(k[1:])): n for k, n in days_ago.items()}


def draw(activity="eating", phase="day", weather=Weather(), hour=12, caption="x", mood="fed"):
    return render(Ira(mood, activity, phase, hour, caption, 0.5), weather)


ACTIVITIES = sorted(path.stem for path in SCENES.glob("*.svg"))
KINDS = ("clear", "cloudy", "overcast", "fog", "rain", "storm")


class Mood(unittest.TestCase):
    def test_fed_today(self):
        ira = look_in_on_ira(ate(d0=12), NOON)
        self.assertEqual((ira.mood, ira.fill), ("fed", 1.0))

    def test_too_many_commits_and_she_takes_the_keyboard(self):
        def day(count):
            return [look_in_on_ira(ate(d0=count), NOON.replace(hour=h)).activity for h in range(7, 24)]

        self.assertNotIn("keyboard", day(29))
        self.assertIn("keyboard", day(30))

    def test_a_busy_day_is_not_spent_entirely_on_the_keyboard(self):
        for back in range(7):
            noon = NOON - timedelta(days=back)
            for kind in KINDS:
                day = [look_in_on_ira({noon.date(): 60}, noon.replace(hour=h), Weather(kind)).activity for h in range(7, 24)]
                self.assertGreaterEqual(day.count("keyboard"), 2)
                self.assertGreaterEqual(len(set(day)), 5)

    def test_one_commit_is_singular(self):
        self.assertEqual((commits(1), commits(2)), ("1 commit", "2 commits"))

    def test_waiting_after_yesterday(self):
        self.assertEqual(look_in_on_ira(ate(d0=0, d1=5), NOON).mood, "waiting")

    def test_waiting_names_the_last_day(self):
        ira = look_in_on_ira(ate(d2=5), NOON)
        self.assertEqual((ira.mood, ira.fill), ("waiting", 0.0))
        captions = {look_in_on_ira(ate(d2=5), NOON.replace(hour=h)).caption for h in range(7, 24)}
        self.assertTrue(any("since Friday" in c for c in captions))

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
        nights = {look_in_on_ira(ate(d1=23), NOON.replace(hour=h)).caption for h in range(7)}
        self.assertTrue(any("23 commits" in c for c in nights))

    def test_every_hour_has_a_palette(self):
        for month in range(1, 13):
            hours = [datetime(2026, month, 15, h, 7, tzinfo=DHAKA) for h in range(24)]
            self.assertEqual({phase_of(t) for t in hours}, set(PALETTES))

    def test_the_sky_follows_the_real_sun(self):
        expected = {
            (12, 27, 5, 7): "night",  # winter sunrise is about 6:40
            (12, 27, 6, 45): "dawn",
            (12, 27, 9, 0): "day",
            (12, 27, 17, 20): "dusk",
            (12, 27, 18, 7): "night",
            (6, 21, 5, 7): "dawn",  # summer sunrise is about 5:10
            (6, 21, 17, 0): "day",
            (6, 21, 18, 45): "dusk",
        }
        for when, phase in expected.items():
            with self.subTest(when=when):
                self.assertEqual(phase_of(datetime(2026, *when, tzinfo=DHAKA)), phase)


class Activities(unittest.TestCase):
    def day(self, weather=Weather()):
        return [look_in_on_ira(ate(d0=5), NOON.replace(hour=h), weather) for h in range(7, 24)]

    def test_a_fed_day_is_varied(self):
        day = self.day()
        self.assertEqual({i.activity for i in day}, {"eating", "watching", "grooming", "napping", "playing"})
        self.assertTrue(all(a.caption != b.caption for a, b in zip(day, day[1:])))

    def test_no_fixed_timetable(self):
        for hour in (9, 21):
            week = [NOON.replace(hour=hour) - timedelta(days=d) for d in range(7)]
            seen = {look_in_on_ira({t.date(): 5}, t).activity for t in week}
            self.assertGreater(len(seen), 1)

    def test_no_butterfly_to_play_with_in_the_rain_or_at_night(self):
        self.assertNotIn("playing", {i.activity for i in self.day(Weather("rain"))})
        self.assertNotIn("playing", {activity_for(t, "night", "clear", True) for t in range(6)})

    def test_every_activity_has_a_scene(self):
        fed = {activity for pair in ROUTINE for activity in pair}
        self.assertEqual(fed | {"sleeping", "sitting", "crying"}, set(ACTIVITIES))

    def test_she_never_does_the_same_thing_two_hours_running(self):
        situations = [(p, k, b) for p in PALETTES for k in KINDS for b in (True, False)]
        for turn in range(len(ROUTINE)):
            now = {activity_for(turn, *s) for s in situations}
            self.assertEqual(now & {activity_for(turn + 1, *s) for s in situations}, set())

    def test_what_she_watches_is_really_there(self):
        for kind in KINDS:
            for ira in self.day(Weather(kind)):
                svg = render(ira, Weather(kind))
                if "bird" in ira.caption.lower() or "Pakhi" in ira.caption:
                    self.assertIn('class="pose"', svg)
                if "tiktiki" in ira.caption:
                    self.assertIn('class="crawl"', svg)
                if "Brishti" in ira.caption:
                    self.assertIn('class="fall"', svg)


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
        for activity in ACTIVITIES:
            for phase in PALETTES:
                with self.subTest(activity=activity, phase=phase):
                    svg = draw(activity, phase, caption="a < b & c")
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
        for kind in KINDS:
            for phase in PALETTES:
                with self.subTest(kind=kind, phase=phase):
                    ET.fromstring(draw(phase=phase, weather=Weather(kind, "<25°C>")))

    def test_the_butterfly_stays_home_in_bad_weather_and_at_night(self):
        self.assertIn('class="fly"', draw())
        self.assertNotIn('class="fly"', draw(weather=Weather("rain")))
        self.assertNotIn('class="fly"', draw(phase="night"))
        self.assertNotIn('class="fly"', draw("playing"))  # she already has one

    def test_the_tiktiki_is_on_the_window_not_the_wire(self):
        svg = draw(phase="night", hour=22)
        self.assertGreater(svg.index('class="crawl"'), svg.index('class="wire"'))
        lizard = svg[svg.index('class="crawl"') :].split("</g>")[0]
        xs = [int(x) for x in re.findall(r"M(\d+) ", lizard)]
        self.assertTrue(all(70 <= x <= 77 for x in xs))  # the bar is 72 to 74, the wire starts at 75
        self.assertNotIn('class="crawl"', draw())

    def test_the_street_keeps_its_hours(self):
        self.assertIn('class="kite"', draw(hour=15))
        self.assertNotIn('class="kite"', draw(hour=11))
        self.assertNotIn('class="kite"', draw(hour=15, weather=Weather("rain")))
        self.assertIn('class="flock"', draw(phase="dusk", hour=18))
        self.assertIn('class="ride"', draw(weather=Weather("rain")))
        self.assertNotIn('class="ride"', draw(phase="night", hour=22))
        self.assertIn('class="lamp"', draw(phase="dusk", hour=18))
        self.assertNotIn('class="lamp"', draw())


class Pixels(unittest.TestCase):
    def test_rows_are_merged(self):
        self.assertEqual(to_paths({(0, 0): "#fff", (1, 0): "#fff"}).count("M"), 1)
        self.assertEqual(to_paths({(0, 0): "#fff", (2, 0): "#fff"}).count("M"), 2)

    def lines(self):
        return [line for lines in CAPTIONS.values() for line in lines]

    def test_every_caption_fits_on_two_lines(self):
        for line in self.lines():
            with self.subTest(line=line):
                full = line.format(n="1,234 commits", day="Wednesday", gone="A whole year")
                self.assertLessEqual(len(wrap(full, 164 / 0.68)), 2)

    def test_font_can_spell_everything_she_says(self):
        words = "".join(line.format(n="1,234 commits", day="", gone="A whole year 5 days") for line in self.lines())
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
        self.assertEqual(draw(), draw())


if __name__ == "__main__":
    unittest.main()
