import unittest

from confirm import reflect


class TwoDayConfirmTest(unittest.TestCase):
    def setUp(self):
        self.current = {"pool": "09:00"}
        self.seen = {}

    def run_day(self, day, value, **more):
        return reflect(self.current, self.seen, {"pool": value}, day, **more)

    def test_first_sight_waits(self):
        self.assertEqual(self.run_day("2030-01-01", "10:00")["waiting"], ["pool"])
        self.assertEqual(self.current["pool"], "09:00")

    def test_second_day_reflects(self):
        self.run_day("2030-01-01", "10:00")
        self.assertEqual(self.run_day("2030-01-02", "10:00")["changed"], ["pool"])
        self.assertEqual(self.current["pool"], "10:00")

    def test_same_day_twice_is_one_sight(self):
        self.run_day("2030-01-01", "10:00")
        self.assertEqual(self.run_day("2030-01-01", "10:00")["waiting"], ["pool"])
        self.assertEqual(self.current["pool"], "09:00")

    def test_one_day_glitch_never_lands(self):
        for day, value in (("2030-01-01", "09:00"), ("2030-01-02", "00:00"), ("2030-01-03", "09:00")):
            self.run_day(day, value)
        self.assertEqual(self.current["pool"], "09:00")

    def test_value_change_restarts_count(self):
        self.run_day("2030-01-01", "10:00")
        self.run_day("2030-01-02", "11:00")
        self.assertEqual(self.run_day("2030-01-03", "10:00")["waiting"], ["pool"])

    def test_incomplete_day_is_not_counted(self):
        self.run_day("2030-01-01", "10:00", complete=False)
        self.assertEqual(self.seen, {})
        self.assertEqual(self.run_day("2030-01-02", "10:00")["waiting"], ["pool"])

    def test_late_old_result_is_skipped(self):
        self.run_day("2030-01-02", "10:00")
        self.assertEqual(self.run_day("2030-01-01", "10:00")["skipped"], "older_than_last")
        self.assertEqual(self.current["pool"], "09:00")

    def test_key_missing_today_is_kept(self):
        reflect(self.current, self.seen, {}, "2030-01-01")
        self.assertEqual(self.current, {"pool": "09:00"})


if __name__ == "__main__":
    unittest.main()
