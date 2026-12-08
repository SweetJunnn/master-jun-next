const assert = require("node:assert/strict");
const { execFileSync, spawnSync } = require("node:child_process");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const test = require("node:test");

const script = join(__dirname, "../scripts/ziwei.cjs");

function chart(...args) {
  return JSON.parse(execFileSync(process.execPath, [script, ...args], {
    cwd: tmpdir(),
    encoding: "utf8",
    env: { ...process.env, TZ: "America/Los_Angeles" },
  }));
}

test("公开文档样例的公农历入口一致，并可查询完整本命与运限", () => {
  const options = ["--hour", "寅", "--sex", "女", "--on", "2027-6-1"];
  const solar = chart("--solar", "2000-8-16", ...options);
  const lunar = chart("--lunar", "2000-7-17", ...options);
  assert.deepEqual(solar, lunar);
  assert.equal(solar.status, "FULL");
  assert.equal(solar.lifePalace, "午");
  assert.equal(solar.palaces.length, 12);
  assert.equal(solar.palaces.flatMap(palace => palace.majorStars).length, 14);
  assert.equal(Object.keys(solar.transformations).length, 4);
  assert.deepEqual(solar.palaces.find(palace => palace.name === "官禄").majorStars.map(star => star.name),
    ["廉贞", "天府"]);
  assert.deepEqual(solar.horoscopes[0].yearly.transformations,
    { 禄: "太阴", 权: "天同", 科: "天机", 忌: "巨门" });
  assert.equal(Object.keys(solar.horoscopes[0].decadal.palaces).length, 12);
});

test("晚子时仍接受正确的民用闰月生日，并单独记录进日口径", () => {
  const result = chart("--lunar", "2023-2-16", "--leap", "--hour", "晚子", "--sex", "男",
    "--on", "2027-6-1", "--on", "2028-6-1", "--scope", "monthly", "--scope", "hourly",
    "--on-hour", "午", "--all-stars");
  assert.equal(result.birth.solar, "2023-4-6");
  assert.deepEqual(result.birth.lunar, { year: 2023, month: 2, day: 16, leap: true });
  assert.deepEqual(result.birth.chartLunar, { year: 2023, month: 2, day: 17, leap: true });
  assert.ok(result.palaces.every(palace => Array.isArray(palace.adjectiveStars)));
  assert.equal(result.horoscopes.length, 2);
  assert.ok(result.horoscopes[0].monthly);
  assert.equal(Object.keys(result.horoscopes[0].hourly.palaces).length, 12);
});

test("拒绝无效公历日期、不存在的闰月和缺时辰的流时请求", () => {
  const cases = [
    [["--solar", "2026-2-30"], /公历日期不存在/],
    [["--lunar", "2000-7-17", "--leap"], /农历日期或闰月不存在/],
    [["--solar", "2000-8-16", "--on", "2027-6-1", "--scope", "hourly"], /须提供 --on-hour/],
  ];
  for (const [args, expected] of cases) {
    const result = spawnSync(process.execPath, [script, "--hour", "寅", "--sex", "女", ...args], {
      encoding: "utf8",
    });
    assert.equal(result.status, 1);
    assert.equal(result.stdout, "");
    assert.match(result.stderr, expected);
  }
});
