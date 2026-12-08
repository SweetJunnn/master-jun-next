# 周易、梅花与六爻

## 周易 interpretation

- Preserve the supplied casting method and line order.
- Read judgment, image, moving-line text, resulting hexagram, and situational structure.
- Use nuclear/opposite/reversed hexagrams only when the school calls for them; do not inflate every reading with every derivative.
- Quote classical text briefly and distinguish quotation from paraphrase.

## 梅花 time casting default

- Year branch numbers: 子1、丑2、寅3、卯4、辰5、巳6、午7、未8、申9、酉10、戌11、亥12.
- Double-hour uses the same branch numbers.
- Trigram remainder: 1乾、2兑、3离、4震、5巽、6坎、7艮、0坤.
- Upper trigram = year + lunar month + lunar day, modulo 8.
- Lower trigram = upper sum + hour number, modulo 8.
- Moving line = total sum, modulo 6; remainder 0 means line 6.
- State that other lineages use different formulas.

使用 `python3 scripts/meihua_time.py --year-branch 午 --month 1 --day 8 --hour 卯 --json` 计算本卦、动爻、变卦及变前变后的体用。年月日时须事前核对；脚本输入的月、日为农历值。

三数法先与用户约定取数口径，此入口接受 `--numbers 3 5 5`；第一数除八取上卦，第二数除八取下卦，三数之和除六取动爻。默认以不动的经卦为体，动的经卦为用。脚本给出阴阳与生克，节令、得气、爻辞和实际问题仍需结合解读。

## 六爻纳甲

Require the six lines or casting result. Verify:

- palace and hexagram;
- Najia stems/branches;
- six relations based on palace element;
- 世应;
- six spirits;
- moving and resulting lines;
- month build, day branch, void, clash, combination, advance/retreat, transformation effects.

Interpret 用神、原神、忌神、仇神 only after the question is precise. Do not select multiple convenient useful gods after seeing the desired answer.

用本地入口装卦，例如：

```sh
python3 scripts/liuyao_chart.py --lines 7 9 8 8 8 8 --month 未 --day 辛卯 --json
```

- 六个值由初爻至上爻记录。6 老阴、7 少阳、8 少阴、9 老阳；6 与 9 变。使用三枚硬币时先固定正面计 3、反面计 2，再相加。也可输入 `--hexagram 地泽临 --moving 2`；静卦省略动爻。只有时间时，用问时梅花，或等用户选定六爻的起卦方式。
- 用 `--at 2026-11-17T11:26+08:00` 可自动取节令月建与日柱，默认本地 00:00 换日，另支持明确的 `--day-boundary 23:00`。月建按该时刻对应的北京时间与节气交接比较。若已有核实的月建、日柱，直接传 `--month` 与 `--day`。
- 默认出人读盘面，`--json` 加变卦全盘、旺衰、伏神、空破、日冲、进退等字段。变爻六亲以本卦宫五行为基准，伏神按本宫纯卦补本卦未现的六亲。`--yongshen` 只标候选六亲爻，同类多爻、伏神及解释由问事和原卦裁定。先读世应、用神和关键动变，再按需要读辅助标记；暗动、墓库、合局等保留引擎口径，不能单项断成败。
- 装卦引擎固定为 [Johnson-Jia/liuyao-divination 的 a6ea4f9 版本](https://github.com/Johnson-Jia/liuyao-divination/tree/a6ea4f975e226ee3553ae3470782ae49d9739346)，MIT 许可随源码保存在 `scripts/vendor/liuyao/LICENSE`。传月建和日柱时仅需 Python 3.9+；按时间自动排历需根目录锁定的 Node 依赖（`npm ci --ignore-scripts`）。两种方式均在本地计算。
