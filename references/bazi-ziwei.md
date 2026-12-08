# 八字与紫微斗数

## Required inputs

- birth date and whether it is Gregorian/lunar;
- exact birth time and uncertainty range;
- birthplace and timezone;
- sex/gender convention required by the chosen school;
- events for time rectification only when the user explicitly requests rectification.

## Bazi workflow

1. Verify four pillars using solar-term month boundaries and declared day-boundary rule.
2. Assess seasonal qi, roots,透干, combinations, clashes, dryness/moisture, and overall structure.
3. Compare pattern, useful-god,调候, and气势 approaches without forcing agreement.
4. Derive luck cycles with declared direction and start-age convention.
5. Tie claims to observable life themes; avoid deterministic claims about death, disease, or disaster.

## Zi Wei workflow

1. Verify lunar date, leap-month handling, birth-hour branch, and life/body palaces.
2. Fix the school and tables for main stars, auxiliaries, 四化, brightness, and decade direction.
3. Generate the chart deterministically; never place stars from memory when a table is available.
4. Read palace triads, opposite palace, transformations, decade/year overlays, and actual life context.
5. If birth time lies near a boundary, compare adjacent-hour charts and report sensitivity.

## Cross-system discipline

- Bazi and Ziwei may describe the same theme through different models; agreement is supportive, disagreement is information.
- Do not retrofit every past event. Ask for a small set of dated events and record misses.
## 本地引擎

Use `scripts/bazi_core.py` to audit a chart only after the four pillars are independently verified. It deliberately refuses to turn civil birth data into pillars: solar-term month boundaries, 23:00 day boundaries, true-solar correction, and historical time standards need a dedicated calendar source.

正式紫微使用技能根目录下的本地命令：

```sh
node scripts/ziwei.cjs --solar 2000-8-16 --hour 寅 --sex 女 --on 2027-6-1
```

- `--hour` 使用已确认的时支，子为早子，晚子单列。出生地、时区、真太阳时、跨日和时辰边界先在外面确认。引擎只接收定好的当地出生日期和时支；用户已选定口径就沿用，仅在争议影响本题且需要校验时对照相邻盘。
- 农历用 `--lunar`，闰月加 `--leap`。本入口使用 [iztro](https://docs.iztro.com/quick-start) 固定版本的默认算法，闰月前半按本月、后半按下月。JSON 保留版本和年界、日界等引擎设置；晚子时同时返回民用出生农历 `birth.lunar` 与实际排盘所用 `birth.chartLunar`。口径不同的命盘先对账，不能把默认算法直接冠以特定流派。
- 默认返回十二宫、十四主星、辅煞星、生年四化、各宫大限区间。重复 `--on` 加指定日期的大限与流年；如需其他运限，用 `--scope` 和 `--on-hour`，见 `--help`。杂曜与十二神煞按需加 `--all-stars`。
- 依赖按根目录锁文件以 `npm ci --ignore-scripts` 安装一次。排盘调用只在本地计算，输出到标准输出。遇到引擎缺失或错误，说明影响；原有 `scripts/ziwei_base.py` 仅用于核对命宫、身宫和顺逆，`BASE_ONLY` 不能用于星曜断语。
