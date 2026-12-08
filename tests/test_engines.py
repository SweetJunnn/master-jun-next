#!/usr/bin/env python3

import sys
import unittest
from pathlib import Path
import json
import subprocess

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from daliuren_core import calculate
from time_basis import resolve
from bazi_core import inspect_chart
from ziwei_base import calculate as ziwei


class DaLiurenRegression(unittest.TestCase):
    def assert_transmissions(self, stem, branch, general, hour, method, expected):
        result = calculate(stem, branch, general, hour)
        self.assertTrue(result["method"].startswith(method))
        self.assertEqual("".join(x["branch"] for x in result["three_transmissions"]), expected)

    def test_recorded_examples(self):
        cases = [
            ("辛", "卯", "未", "戌", "昴星", "子未子"),
            ("癸", "未", "未", "未", "伏吟", "丑戌未"),
            ("癸", "未", "未", "申", "弹射", "巳辰卯"),
            ("己", "丑", "未", "巳", "元首", "卯巳未"),
            ("己", "丑", "未", "午", "元首", "寅卯辰"),
            ("己", "丑", "未", "酉", "重审", "亥酉未"),
            ("己", "丑", "未", "戌", "昴星", "子辰戌"),
            ("己", "丑", "未", "亥", "涉害", "巳丑酉"),
            ("庚", "午", "未", "巳", "涉害", "申戌子"),
        ]
        for case in cases:
            with self.subTest(case=case): self.assert_transmissions(*case)


class SupportEngines(unittest.TestCase):
    def test_boundary_detection(self):
        x = resolve("2026-07-17T12:00:00+08:00", "昨天", "10:59", 5)
        self.assertEqual(x["date"], "2026-07-16"); self.assertTrue(x["boundary_sensitive"])

    def test_bazi_verified_input(self):
        x = inspect_chart(["甲子", "丙寅", "癸亥", "癸亥"])
        self.assertEqual(x["day_master"], "癸"); self.assertIn("子", x["roots"])

    def test_ziwei_base(self):
        x = ziwei(1, "申", "乙", "女")
        self.assertEqual(x["major_cycle_direction"], "顺"); self.assertEqual(x["status"], "BASE_ONLY")

    def test_meihua_from_numbers(self):
        script = Path(__file__).parents[1] / "scripts" / "meihua_time.py"
        output = subprocess.check_output(
            [sys.executable, str(script), "--numbers", "3", "5", "5", "--json"], text=True
        )
        result = json.loads(output)
        self.assertEqual(result["hexagram"], "火风鼎")
        self.assertEqual(result["moving_line"], 1)
        self.assertEqual(result["changed_hexagram"], "火天大有")
        self.assertEqual(result["body_use"]["relation"], "用生体")
        self.assertEqual(result["changed_body_use"]["relation"], "体克用")

    def test_meihua_time_and_upper_moving_line(self):
        script = Path(__file__).parents[1] / "scripts" / "meihua_time.py"
        output = subprocess.check_output(
            [sys.executable, str(script), "--year-branch", "酉", "--month", "1",
             "--day", "5", "--hour", "子", "--json"], text=True
        )
        result = json.loads(output)
        self.assertEqual((result["hexagram"], result["moving_line"]), ("地天泰", 5))
        self.assertEqual(result["changed_hexagram"], "水天需")
        self.assertEqual(result["body_use"]["body"], "乾")


if __name__ == "__main__": unittest.main()
