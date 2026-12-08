#!/usr/bin/env node
"use strict";

const { parseArgs } = require("node:util");
const hours = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥", "晚子"];
const transformations = ["禄", "权", "科", "忌"];
const usage = `紫微斗数完整排盘（本地 iztro）
  node scripts/ziwei.cjs (--solar YYYY-M-D | --lunar YYYY-M-D [--leap])
    --hour 子|丑|寅|卯|辰|巳|午|未|申|酉|戌|亥|晚子 --sex 男|女
    [--on YYYY-M-D ...] [--scope decadal|age|yearly|monthly|daily|hourly ...]
    [--on-hour 时支] [--all-stars]

--hour 传入已确认的时支；子代表早子。日期采用当地民用日期。
--on 默认输出所给日期的大限、流年。流时必须提供 --on-hour。
--all-stars 加入杂曜及十二神煞。不加时仍保留全部十四主星及其四化、十二宫与辅煞星。`;

function dateParts(value, solar) {
  if (!/^\d{4}-\d{1,2}-\d{1,2}$/.test(value)) {
    throw new Error("日期须为 YYYY-M-D。");
  }
  const parts = value.split("-").map(Number);
  const [year, month, day] = parts;
  if (year < 100 || month < 1 || month > 12 || day < 1 || day > (solar ? 31 : 30)) {
    throw new Error("日期超出范围。");
  }
  if (solar) {
    const checked = new Date(Date.UTC(year, month - 1, day));
    if (checked.getUTCMonth() !== month - 1 || checked.getUTCDate() !== day) {
      throw new Error("公历日期不存在。");
    }
  }
  return parts;
}

function serializeStar(star) {
  const result = { name: star.name };
  if (star.brightness) result.brightness = star.brightness;
  if (star.mutagen) result.mutagen = star.mutagen;
  return result;
}

function serializePalace(palace, allStars) {
  const result = {
    name: palace.name,
    stem: palace.heavenlyStem,
    branch: palace.earthlyBranch,
    isBodyPalace: palace.isBodyPalace,
    majorStars: palace.majorStars.map(serializeStar),
    minorStars: palace.minorStars.map(serializeStar),
    decadal: palace.decadal,
  };
  if (allStars) {
    result.adjectiveStars = palace.adjectiveStars.map(serializeStar);
    result.twelveStages = [palace.changsheng12, palace.boshi12, palace.jiangqian12, palace.suiqian12];
  }
  return result;
}

function serializeScope(scope, palaces, allStars) {
  const result = {
    stem: scope.heavenlyStem,
    branch: scope.earthlyBranch,
    palaces: Object.fromEntries(palaces.map((p, index) => [p.earthlyBranch, scope.palaceNames[index]])),
    transformations: Object.fromEntries(transformations.map((name, index) => [name, scope.mutagen[index]])),
  };
  if (scope.stars) {
    result.stars = Object.fromEntries(palaces.flatMap((p, index) => {
      const stars = scope.stars[index];
      return stars?.length ? [[p.earthlyBranch, stars.map(serializeStar)]] : [];
    }));
  }
  if (allStars && scope.yearlyDecStar) result.yearlyDecStar = scope.yearlyDecStar;
  return result;
}

function lunarInput(chart) {
  const { lunarYear, lunarMonth, lunarDay, isLeap } = chart.rawDates.lunarDate;
  return { year: lunarYear, month: lunarMonth, day: lunarDay, leap: isLeap };
}

function main() {
  const { values } = parseArgs({ options: {
    solar: { type: "string" },
    lunar: { type: "string" },
    leap: { type: "boolean" },
    hour: { type: "string" },
    sex: { type: "string" },
    on: { type: "string", multiple: true },
    scope: { type: "string", multiple: true },
    "on-hour": { type: "string" },
    "all-stars": { type: "boolean" },
    help: { type: "boolean", short: "h" },
  } });

  if (values.help) {
    console.log(usage);
    return;
  }
  if (Boolean(values.solar) === Boolean(values.lunar) || (values.leap && !values.lunar)) {
    throw new Error("请在 --solar 和 --lunar 中选一个；--leap 仅用于农历。");
  }
  const hourIndex = hours.indexOf(values.hour);
  if (hourIndex < 0 || !["男", "女"].includes(values.sex)) {
    throw new Error("请提供已确认的 --hour 时支和 --sex（男或女）。");
  }
  const scopes = values.scope ?? ["decadal", "yearly"];
  const allowedScopes = ["decadal", "age", "yearly", "monthly", "daily", "hourly"];
  if (scopes.some(scope => !allowedScopes.includes(scope))) {
    throw new Error("未知运限范围，请查看 --help。");
  }
  const targetHour = values["on-hour"];
  if ((values.scope || targetHour) && !values.on) throw new Error("查询运限须提供 --on 日期。");
  if (scopes.includes("hourly") && !targetHour) throw new Error("查询流时须提供 --on-hour。");
  const targetHourIndex = targetHour ? hours.indexOf(targetHour) : 6;
  if (targetHourIndex < 0) throw new Error("--on-hour 须传入有效时支。");

  const birthParts = dateParts(values.solar ?? values.lunar, Boolean(values.solar));
  const targetDates = (values.on ?? []).map(date => dateParts(date, true).join("-"));
  let engine;
  try {
    engine = require("iztro");
  } catch (error) {
    if (error.code !== "MODULE_NOT_FOUND") throw error;
    throw new Error("紫微引擎依赖未安装。请从技能根目录运行 npm ci --ignore-scripts。");
  }
  const { astro, version } = engine;
  const birthDate = birthParts.join("-");
  const cast = index => values.solar
    ? astro.bySolar(birthDate, index, values.sex, true, "zh-CN")
    : astro.byLunar(birthDate, index, values.sex, Boolean(values.leap), true, "zh-CN");
  const chart = cast(hourIndex);
  const chartLunar = lunarInput(chart);
  // 晚子按引擎口径可进一日，输入校验仍使用出生当天。
  const civilLunar = values.hour === "晚子" ? lunarInput(cast(6)) : chartLunar;
  if (values.lunar && ([civilLunar.year, civilLunar.month, civilLunar.day].join("-") !== birthDate ||
    civilLunar.leap !== Boolean(values.leap))) {
    throw new Error("指定的农历日期或闰月不存在。");
  }

  const majorStars = chart.palaces.flatMap(palace => palace.majorStars);
  const natalTransformations = chart.palaces.flatMap(palace =>
    [...palace.majorStars, ...palace.minorStars, ...palace.adjectiveStars]
      .filter(star => star.mutagen)
      .map(star => [star.mutagen, { star: star.name, branch: palace.earthlyBranch }]),
  );
  if (new Set(chart.palaces.map(palace => palace.earthlyBranch)).size !== 12 ||
    new Set(majorStars.map(star => star.name)).size !== 14 ||
    new Set(natalTransformations.map(([name]) => name)).size !== 4) {
    throw new Error("紫微引擎输出不完整，无法生成正式命盘。");
  }

  const { algorithm, yearDivide, dayDivide, ageDivide, horoscopeDivide } = astro.getConfig();
  const result = {
    status: "FULL",
    engine: { name: "iztro", version },
    convention: { algorithm, yearDivide, dayDivide, ageDivide, horoscopeDivide, fixLeap: true },
    birth: {
      solar: chart.solarDate,
      lunar: civilLunar,
      hour: values.hour,
      sex: values.sex,
    },
    lifePalace: chart.earthlyBranchOfSoulPalace,
    bodyPalace: chart.earthlyBranchOfBodyPalace,
    fiveElementsClass: chart.fiveElementsClass,
    transformations: Object.fromEntries(natalTransformations),
    palaces: chart.palaces.map(palace => serializePalace(palace, values["all-stars"])),
  };
  if (values.hour === "晚子") result.birth.chartLunar = chartLunar;
  if (targetDates.length) {
    result.horoscopes = targetDates.map(date => {
      const horoscope = chart.horoscope(date, targetHourIndex);
      const item = { date, nominalAge: horoscope.age.nominalAge };
      if (targetHour) item.hour = targetHour;
      for (const scope of new Set(scopes)) {
        item[scope] = serializeScope(horoscope[scope], chart.palaces, values["all-stars"]);
      }
      return item;
    });
  }
  console.log(JSON.stringify(result));
}

try {
  main();
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
