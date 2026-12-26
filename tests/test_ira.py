import re
import unittest
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone

from ira.feeding import DHAKA, look_in_on_ira, parse_calendar, phase_of
from ira.fur import brush
from ira.scene import PALETTES, render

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
        for mood in ("fed", "busy", "waiting", "starving", "asleep"):
            for phase in PALETTES:
                with self.subTest(mood=mood, phase=phase):
                    svg = render(mood, phase, "a < b & c", 0.5)
                    ET.fromstring(svg)
                    self.assertNotIn("<script", svg)
                    self.assertNotIn("nan", svg)


class Fur(unittest.TestCase):
    def test_tail_shapes_share_a_structure_so_they_can_morph(self):
        spines = ([(0, 0), (50, 10), (90, -20), (80, -90)], [(0, 0), (40, 0), (20, -60), (-60, -80)])
        shapes = [re.sub(r"[-\d.]+", "#", brush(spine, 20)) for spine in spines]
        self.assertEqual(shapes[0], shapes[1])

    def test_drawing_is_repeatable(self):
        self.assertEqual(render("fed", "day", "x", 1), render("fed", "day", "x", 1))


if __name__ == "__main__":
    unittest.main()
