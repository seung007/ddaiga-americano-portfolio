import unittest

from value_guard import merge

FIELDS = ("opens", "closes")


class HumanValueGuardTest(unittest.TestCase):
    def test_human_value_is_kept_and_reported(self):
        before = {"pool": {"opens": "09:00", "by": "human"}}
        merged, updated, differs = merge(before, {"pool": {"opens": "10:00"}}, FIELDS)
        self.assertEqual(merged["pool"]["opens"], "09:00")
        self.assertEqual(updated, [])
        self.assertEqual(differs, [{"key": "pool", "field": "opens", "human": "09:00", "read": "10:00"}])

    def test_unmarked_entry_counts_as_human(self):
        merged, _, differs = merge({"pool": {"opens": "09:00"}}, {"pool": {"opens": "10:00"}}, FIELDS)
        self.assertEqual(merged["pool"]["opens"], "09:00")
        self.assertEqual(len(differs), 1)

    def test_blank_human_field_is_reported_not_filled(self):
        merged, _, differs = merge({"pool": {"opens": "09:00"}}, {"pool": {"closes": "21:00"}}, FIELDS)
        self.assertNotIn("closes", merged["pool"])
        self.assertIsNone(differs[0]["human"])

    def test_bot_value_is_updated(self):
        before = {"pool": {"opens": "09:00", "by": "bot"}}
        merged, updated, differs = merge(before, {"pool": {"opens": "10:00"}}, FIELDS)
        self.assertEqual(merged["pool"]["opens"], "10:00")
        self.assertEqual(updated, [("pool", ["opens"])])
        self.assertEqual(differs, [])

    def test_missing_read_does_not_erase(self):
        before = {"pool": {"opens": "09:00", "closes": "21:00", "by": "bot"}}
        merged, updated, _ = merge(before, {"pool": {"opens": None, "closes": ""}}, FIELDS)
        self.assertEqual(merged, before)
        self.assertEqual(updated, [])

    def test_new_entry_is_marked_as_bot(self):
        merged, _, _ = merge({}, {"gym": {"opens": "06:00", "memo": "정한 칸이 아님"}}, FIELDS)
        self.assertEqual(merged["gym"], {"opens": "06:00", "by": "bot"})

    def test_input_is_not_changed(self):
        before = {"pool": {"opens": "09:00", "by": "bot"}}
        merge(before, {"pool": {"opens": "10:00"}}, FIELDS)
        self.assertEqual(before["pool"]["opens"], "09:00")


if __name__ == "__main__":
    unittest.main()
