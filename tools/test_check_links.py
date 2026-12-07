"""Tests for the pure part of tools/check_links.py (no network). Run from the repo root:
python3 -m unittest discover -s tools -p "test_*.py"
"""
import unittest
from check_links import verdict, mark_archived

ALI_NOT_FOUND = "AliExpress\n0\nSorry, the page you requested can not be found:(\nربما تحب أيضاً"
ALI_CAPTCHA = "AliExpress\nWe need to check if you are a robot.\nSlide to verify"
ALI_LIVE = "AliExpress\n323.79ر.س.\n72 التقييمات\n120 مُباع"
AMZ_GONE = "Currently unavailable.\nWe don't know when or if this item will be back in stock."
AMZ_LIVE = "Huawei Band 11 Pro\nIn stock.\n189.15 ريال"


class VerdictTests(unittest.TestCase):
    def test_aliexpress_not_found_with_can_not_is_dead(self):
        # Regression: the regex used to miss "can not be found" and marked this page "ok".
        self.assertEqual(verdict("AliExpress", 200, ALI_NOT_FOUND), "dead")

    def test_aliexpress_live_page_is_ok(self):
        self.assertEqual(verdict("AliExpress", 200, ALI_LIVE), "ok")

    def test_aliexpress_robot_check_is_unknown_not_ok(self):
        # Regression: the robot check page returns 200 and used to pass as "ok".
        self.assertEqual(verdict("AliExpress", 200, ALI_CAPTCHA), "unknown")

    def test_amazon_unavailable_is_dead(self):
        self.assertEqual(verdict("Amazon", 200, AMZ_GONE), "dead")

    def test_amazon_live_is_ok(self):
        self.assertEqual(verdict("Amazon", 200, AMZ_LIVE), "ok")

    def test_non_200_is_unknown_and_never_counts_as_dead(self):
        self.assertEqual(verdict("Amazon", 403, AMZ_GONE), "unknown")
        self.assertEqual(verdict("AliExpress", 500, ALI_NOT_FOUND), "unknown")


class ArchiveTests(unittest.TestCase):
    def test_mark_archived_records_reason_and_time(self):
        o = {"slug": "offer-1"}
        mark_archived(o, "dead", "2026-12-07T12:00:00+00:00")
        self.assertTrue(o["archived"])
        self.assertEqual(o["archive_reason"], "dead")
        self.assertEqual(o["updated"], "2026-12-07T12:00:00+00:00")

    def test_reason_must_be_known(self):
        with self.assertRaises(ValueError):
            mark_archived({"slug": "offer-1"}, "whatever", "2026-12-07T12:00:00+00:00")


if __name__ == "__main__":
    unittest.main()
