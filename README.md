# 大师新版 · Master Jun Next

面向 Codex 的独立 Agent Skill。支持八字结构校验、完整紫微、梅花、大小六壬和六爻纳甲。按需要输出短断或详读，长读给出阶段变化和能检验的迹象。

## 下载安装到 Codex

在 macOS / Linux 终端运行：

```sh
git clone https://github.com/SweetJunnn/master-jun-next.git ~/.codex/skills/master-jun-next
cd ~/.codex/skills/master-jun-next
npm ci --ignore-scripts
```

也可以在 GitHub 点 **Code → Download ZIP**，解压后把包含 `SKILL.md` 的文件夹命名为 `master-jun-next` 并放到 `~/.codex/skills/`，再在该目录安装依赖。打开新任务，发「大师新版」或显式调用 `$master-jun-next`。

Python 3.9+ 用于本地起卦脚本。Node.js 18+ 用于紫微与六爻的自动历法。完成依赖安装后，排盘本身可离线运行。

## 试一试

> 大师新版，用示例公历 2000 年 8 月 16 日、寅时、女排紫微。先告诉我命身宫和官禄宫，再以 2027 年为例解释趋势是怎么推出来的。

> 大师新版，给六爻示例装卦。初爻至上爻是 7、9、8、8、8、8，未月辛卯日。列出本卦、世应、旬空和动爻。

## 验证

```sh
python3 -m unittest discover -s tests -v
node --test tests/ziwei.test.cjs
```

紫微采用固定版本的 [iztro](https://github.com/SylarLong/iztro)。六爻采用固定提交的 [Liuyao Divination](https://github.com/Johnson-Jia/liuyao-divination)，引擎随附原作者的 MIT 许可。样例用于验证排盘和接口，传统解读不代表经验证的事件预测。本项目使用合成或公开的示例数据。
