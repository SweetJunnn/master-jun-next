import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "liuyao_chart.py"


def run_chart(*args):
    return subprocess.run([sys.executable, str(SCRIPT), "--json", *args],
                          capture_output=True, text=True)


class LiuyaoEntry(unittest.TestCase):
    def chart(self, *args):
        result = run_chart(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_canonical_case_from_six_values(self):
        result = self.chart("--lines", "7", "9", "8", "8", "8", "8",
                            "--month", "未", "--day", "辛卯", "--yongshen", "妻财")
        self.assertEqual((result["hexagram"], result["changed_hexagram"]), ("地泽临", "地雷复"))
        self.assertEqual((result["world_pos"], result["response_pos"]), (2, 5))
        self.assertEqual(result["xunkong"], ["午", "未"])
        self.assertEqual(result["yongshen_positions"], [5])
        self.assertEqual(result["lines"][1]["change_zhi"], "寅")
        self.assertEqual(result["lines"][1]["jin_tui"], "化退神")
        self.assertTrue(result["lines"][5]["dark_move"])
        self.assertEqual(len(result["changed_lines"]), 6)

    def test_static_and_missing_relation(self):
        result = self.chart("--hexagram", "天地否", "--month", "亥", "--day", "乙未")
        self.assertIsNone(result["changed_hexagram"])
        self.assertEqual(result["changed_lines"], [])
        self.assertEqual(result["hidden_lines"], [
            {"position": 1, "gan": "甲", "zhi": "子", "element": "水", "relation": "子孙"}
        ])

    def test_calendar_conventions(self):
        args = ("--hexagram", "乾", "--at", "2026-11-17T23:30+08:00")
        midnight = self.chart(*args)
        early = self.chart(*args, "--day-boundary", "23:00")
        self.assertEqual((midnight["month_zhi"], midnight["day_gz"]), ("亥", "乙未"))
        self.assertEqual(early["day_gz"], "丙申")
        before = self.chart("--hexagram", "乾", "--at", "2027-02-04T00:00+08:00")
        after = self.chart("--hexagram", "乾", "--at", "2027-02-04T23:59+08:00")
        self.assertEqual((before["month_zhi"], after["month_zhi"]), ("丑", "寅"))

    def test_invalid_pillar_and_conflicting_lines(self):
        self.assertNotEqual(run_chart("--hexagram", "乾", "--month", "亥", "--day", "甲丑").returncode, 0)
        result = run_chart("--lines", "7", "7", "7", "7", "7", "7", "--moving", "1",
                           "--month", "亥", "--day", "乙未")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
