#!/usr/bin/env python3
"""梅花易数问时、三数起卦和体用核对。"""

import argparse
import json

from vendor.liuyao.data import BAGUA, HEXAGRAMS, WUXING_KE, WUXING_SHENG

BRANCHES = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
TRIGRAMS = {1: "乾", 2: "兑", 3: "离", 4: "震", 5: "巽", 6: "坎", 7: "艮", 0: "坤"}
TRIGRAM_BY_LINES = {tuple(data["yao"]): name for name, data in BAGUA.items()}
HEXAGRAM_BY_TRIGRAMS = {(data["upper"], data["lower"]): data["name"]
                        for data in HEXAGRAMS.values()}


def calculate(year_branch: str, lunar_month: int, lunar_day: int, hour_branch: str):
    if year_branch not in BRANCHES or hour_branch not in BRANCHES:
        raise ValueError("invalid branch")
    if not 1 <= lunar_month <= 12 or not 1 <= lunar_day <= 30:
        raise ValueError("invalid lunar month/day")
    y = BRANCHES.index(year_branch) + 1
    h = BRANCHES.index(hour_branch) + 1
    upper_sum = y + lunar_month + lunar_day
    total = upper_sum + h
    upper = TRIGRAMS[upper_sum % 8]
    lower = TRIGRAMS[total % 8]
    moving = total % 6 or 6
    return y, h, upper_sum, total, upper, lower, moving


def body_use(body, use):
    body_element, use_element = BAGUA[body]["wx"], BAGUA[use]["wx"]
    if body_element == use_element:
        relation = "比和"
    elif WUXING_SHENG[body_element] == use_element:
        relation = "体生用"
    elif WUXING_SHENG[use_element] == body_element:
        relation = "用生体"
    elif WUXING_KE[body_element] == use_element:
        relation = "体克用"
    else:
        relation = "用克体"
    return {"body": body, "body_element": body_element, "use": use,
            "use_element": use_element, "relation": relation}


def chart(upper, lower, moving):
    lines = BAGUA[lower]["yao"] + BAGUA[upper]["yao"]
    changed_lines = lines.copy()
    changed_lines[moving - 1] ^= 1
    changed_upper = TRIGRAM_BY_LINES[tuple(changed_lines[3:])]
    changed_lower = TRIGRAM_BY_LINES[tuple(changed_lines[:3])]
    body, use = (upper, lower) if moving <= 3 else (lower, upper)
    changed_use = changed_lower if moving <= 3 else changed_upper
    return {
        "hexagram": HEXAGRAM_BY_TRIGRAMS[(upper, lower)], "upper": upper, "lower": lower,
        "line_order": "初爻至上爻", "lines": lines, "moving_line": moving,
        "moving_polarity": "九" if lines[moving - 1] else "六",
        "changed_hexagram": HEXAGRAM_BY_TRIGRAMS[(changed_upper, changed_lower)],
        "changed_upper": changed_upper, "changed_lower": changed_lower,
        "changed_lines": changed_lines, "body_use": body_use(body, use),
        "changed_body_use": body_use(body, changed_use),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--year-branch", choices=BRANCHES)
    source.add_argument("--numbers", type=int, nargs=3, metavar=("UPPER", "LOWER", "THIRD"),
                        help="三个 1–99 的整数，前两数定上下卦，三数之和定动爻")
    parser.add_argument("--month", type=int)
    parser.add_argument("--day", type=int)
    parser.add_argument("--hour", choices=BRANCHES)
    parser.add_argument("--json", action="store_true", help="输出结构化盘面")
    args = parser.parse_args()
    if args.numbers:
        if any(value is not None for value in (args.month, args.day, args.hour)):
            parser.error("报数和问时参数请分开使用。")
        if any(not 1 <= value <= 99 for value in args.numbers):
            parser.error("请提供三个 1–99 的整数。")
        first, second, _ = args.numbers
        total = sum(args.numbers)
        upper, lower = TRIGRAMS[first % 8], TRIGRAMS[second % 8]
        moving = total % 6 or 6
        convention = "三数报数：第一数定上卦，第二数定下卦，三数之和定动爻"
        inputs = {"numbers": args.numbers, "total": total}
    else:
        if any(value is None for value in (args.month, args.day, args.hour)):
            parser.error("问时起卦须同时提供 --month、--day、--hour。")
        try:
            y, h, upper_sum, total, upper, lower, moving = calculate(
                args.year_branch, args.month, args.day, args.hour
            )
        except ValueError as error:
            parser.error(str(error))
        convention = "问时：年支数加农历月日取上卦，再加时支数取下卦和动爻"
        inputs = {"year_number": y, "hour_number": h, "upper_sum": upper_sum, "total": total,
                  "year_branch": args.year_branch, "month": args.month, "day": args.day,
                  "hour": args.hour}
    result = chart(upper, lower, moving)
    if args.json:
        print(json.dumps({"convention": convention, "inputs": inputs, **result}, ensure_ascii=False))
    else:
        print(f"convention={convention}")
        print(" ".join(f"{key}={value}" for key, value in inputs.items()))
        print(f"upper={upper} lower={lower} moving_line={moving}")
        print(f"{result['hexagram']} → {result['changed_hexagram']}；"
              f"本卦{result['body_use']['relation']}，变卦{result['changed_body_use']['relation']}")


if __name__ == "__main__":
    main()
