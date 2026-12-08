#!/usr/bin/env python3
"""Local Six Lines casting using a pinned Liuyao Divination engine."""

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
from liuyao import cast_board, find_hexagram, format_board, HEXAGRAMS
from liuyao.data import BAGUA, DIZHI, TIANGAN


UPSTREAM = "a6ea4f975e226ee3553ae3470782ae49d9739346"
RELATIONS = ("父母", "兄弟", "子孙", "妻财", "官鬼")
LINE_PATTERN = {
    tuple(BAGUA[record["lower"]]["yao"] + BAGUA[record["upper"]]["yao"]): record["name"]
    for record in HEXAGRAMS.values()
}


def calendar(at, day_boundary):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})", at):
        raise ValueError("--at 须为当地民用时间并带 UTC 偏移，如 2026-11-17T11:26+08:00。")
    local_time = datetime.fromisoformat(at.replace("Z", "+00:00"))
    china_time = local_time.astimezone(timezone(timedelta(hours=8)))
    day_time = local_time
    if day_boundary == "23:00" and local_time.hour == 23:
        day_time += timedelta(days=1)
    js = """
const { Solar } = require('lunar-typescript');
const { at, day } = JSON.parse(process.argv[1]);
const month = Solar.fromYmdHms(...at).getLunar().getMonthInGanZhiExact();
const pillar = Solar.fromYmd(...day).getLunar().getDayInGanZhi();
console.log(JSON.stringify({month, pillar}));
"""
    args = {
        "at": [china_time.year, china_time.month, china_time.day,
               china_time.hour, china_time.minute, china_time.second],
        "day": [day_time.year, day_time.month, day_time.day],
    }
    result = subprocess.run(
        ["node", "-e", js, json.dumps(args)], cwd=Path(__file__).resolve().parents[1],
        check=True, capture_output=True, text=True,
    )
    pillars = json.loads(result.stdout)
    return pillars["month"][-1], pillars["pillar"], {
        "at": at, "day_boundary": day_boundary, "month_pillar": pillars["month"],
        "month_boundary": "节令（精确节气按 UTC+08:00 比对）",
        "engine": "lunar-typescript@1.8.7",
    }


def hidden_lines(board):
    present = {line.qin for line in board.lines}
    home = cast_board(board.palace, [], board.month_zhi, board.day_gz)
    return [
        {"position": line.position, "gan": line.gan, "zhi": line.zhi,
         "element": line.wx, "relation": line.qin}
        for line in home.lines if line.qin not in present
    ]


def main():
    parser = argparse.ArgumentParser(description="六爻纳甲排盘，六爻一律从初爻到上爻。")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--lines", type=int, nargs=6, choices=(6, 7, 8, 9),
                        help="6 老阴、7 少阳、8 少阴、9 老阳")
    source.add_argument("--hexagram", help="已知的本卦名称")
    parser.add_argument("--moving", type=int, nargs="*", choices=range(1, 7),
                        help="配合卦名使用，动爻爻位 1–6，无动爻可省略")
    parser.add_argument("--month", choices=list(DIZHI), help="已核实的节令月建")
    parser.add_argument("--day", help="已核实的日干支")
    parser.add_argument("--at", help="代替 --month/--day，输入带偏移的当地民用时间")
    parser.add_argument("--day-boundary", choices=("00:00", "23:00"), help="与 --at 同用，默认 00:00")
    parser.add_argument("--yongshen", choices=RELATIONS, help="事先选定的用神六亲")
    parser.add_argument("--json", action="store_true", help="输出完整结构化盘面")
    args = parser.parse_args()

    if args.lines and args.moving is not None:
        parser.error("六个爻值已经包含动静，--moving 仅用于 --hexagram。")
    if (args.at and (args.month or args.day)) or (not args.at and not (args.month and args.day)):
        parser.error("请提供 --at，或同时提供已核对的 --month 与 --day。")
    if args.day_boundary and not args.at:
        parser.error("--day-boundary 仅用于 --at。")
    moving = args.moving or []
    if len(set(moving)) != len(moving):
        parser.error("动爻爻位不能重复。")
    hexagram = args.hexagram
    if args.lines:
        hexagram = LINE_PATTERN[tuple(value % 2 for value in args.lines)]
        moving = [index for index, value in enumerate(args.lines, 1) if value in (6, 9)]

    try:
        if args.at:
            month, day, time_basis = calendar(args.at, args.day_boundary or "00:00")
        else:
            month, day, time_basis = args.month, args.day, {"source": "已核对的月建、日柱"}
        valid_days = {TIANGAN[i % 10] + DIZHI[i % 12] for i in range(60)}
        if day not in valid_days:
            raise ValueError("日柱须是有效的六十甲子干支，例如辛卯。")
        board = cast_board(hexagram, moving, month, day, args.yongshen)
        hidden = hidden_lines(board)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    except subprocess.CalledProcessError:
        parser.error("历法引擎调用失败，请检查本地 Node 依赖，或提供已核对的 --month 和 --day。")

    if not args.json:
        if not moving:
            board.changed_hexagram = None
        print(format_board(board))
        if hidden:
            print("伏神：" + "，".join(
                f'{line["position"]}爻 {line["gan"]}{line["zhi"]} {line["relation"]}' for line in hidden
            ))
        return

    result = {key: value for key, value in vars(board).items()
              if key not in ("lines", "yongshen_lines")}
    result.update({
        "source": {"engine": "Johnson-Jia/liuyao-divination", "revision": UPSTREAM},
        "line_order": "初爻至上爻",
        "input_lines": args.lines,
        "time_basis": time_basis,
        "lines": [dict(vars(line), tags=line.label()) for line in board.lines],
        "moving_positions": moving,
        "hidden_lines": hidden,
        "yongshen_positions": [line.position for line in board.yongshen_lines],
        "changed_lines": board.changed_line_info() if moving else [],
        "changed_hexagram": board.changed_hexagram if moving else None,
    })
    if moving:
        changed = find_hexagram(board.changed_hexagram)
        result["changed_palace"] = changed["palace"]
        result["changed_world_pos"] = changed["world"]
        result["changed_response_pos"] = (changed["world"] + 2) % 6 + 1
    else:
        for key in ("gua_bian", "changed_lower_gua", "changed_upper_gua",
                    "changed_is_liuhe", "changed_is_liuchong"):
            result[key] = None
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
