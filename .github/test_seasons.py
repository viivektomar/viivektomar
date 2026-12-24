from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import TestCase
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

from cards import streaks
from seasons import make, scene


class StudioTests(TestCase):
    def test_calendar(self):
        months = [0, 0, 1, 1, 1, 2, 2, 2, 2, 3, 3, 0]
        hours = [3]*6 + [0]*4 + [1]*7 + [2]*2 + [3]*5
        for month, season in enumerate(months, 1):
            for hour, period in enumerate(hours):
                self.assertEqual(scene(datetime(2026, month, 1, hour)), (season, period))

    def test_midnight(self):
        now = datetime(2026, 12, 23, 18, 30, tzinfo=timezone.utc)
        today = now.astimezone(ZoneInfo("Asia/Kolkata")).date()
        self.assertEqual(today.day, 24)
        days = {today - timedelta(days=i): 1 for i in range(7)}
        self.assertEqual(streaks(days, today)[0][0], 7)

    def test_artwork(self):
        template = Path(__file__).with_name("studio.svg").read_text()
        for season in range(4):
            for period in range(4):
                for dark in (True, False):
                    banner, roof = make(template, season, period, dark)
                    for svg in (banner, roof):
                        ElementTree.fromstring(svg)
                        self.assertIn("prefers-reduced-motion", svg)
                    self.assertIn('id="commit0"', banner)
                    self.assertIn('class="run"', roof)
                    self.assertIn(["e2f4ff", "d16d56", "ffb435", "e87736"][season], roof)
