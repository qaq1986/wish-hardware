# Wish Hardware

[![tests](https://github.com/qaq1986/wish-hardware/actions/workflows/tests.yml/badge.svg)](https://github.com/qaq1986/wish-hardware/actions)

**许愿式硬件开发 Agent Skill：一句话 → 可测需求 → 方案/选型 → 嘉立创EDA .eprj3 → 证据。**

[演示视频 docs/demo.mp4](docs/demo.mp4)（33 秒，5 页说明 + 真实原理图截图） · [封面](docs/demo-cover.png)

## 是什么

你对 agent 说：

> 许愿：我想做一个 USB 5V 供电的 555 呼吸灯板，板子不超过 30×30 mm，带电源指示灯。

端到端跑过的最小例子（可直接看）：

> 许愿：我想做一个 5V 供电的红色 LED 指示灯模块：2P 2.54mm 排针输入，1kΩ 限流电阻，0603 红色 LED。

这个 skill 会要求 agent 按固定流程把它落实：

1. 从一句话里抽出 **可测的 R# 需求**、显式假设与锁定约束；
2. 做电源预算、器件选型、关键决策记录与风险表；
3. 用 **easyeda-cli / lceda-pro** 在嘉立创EDA专业版里建可编辑的 `.eprj3` 工程；
4. 用 **EPRJ Doctor** 和官方 **format validate** 检查；
5. 输出 BOM、制造文件与带证据的 `report.md`；
6. 用户追加/变更需求时，在原工程上做增量改版与 diff 回归。

它是一个 **workflow skill**（SKILL.md + 状态/证据脚本），不是一个能自动生成任意电路的大模型。设计、写代码、跑命令仍由 agent 完成；skill 规定了必须做什么、什么才能算“完成”。

## 安装

把整个 `wish-hardware` 文件夹放进你的 skill 目录：

- DSH（个人）：`~/.dsh/skills/wish-hardware/`（Windows 示例：`C:\Users\<你>\.dsh\skills\wish-hardware\`）
- Claude Code：`~/.claude/skills/wish-hardware/`
- 或作为项目级 skill 放在项目的 `.dsh/skills/wish-hardware/`。

安装后在对话里说一句「许愿：……」，或直接说「用 wish-hardware 帮我设计一个……」即可触发。

## 目录

```
SKILL.md                          # 主流程 / 硬性原则 / 交付定义
scripts/wishctl.py                # 状态管理、需求/锁/变更记录、verify
references/requirement-gate.md    # 一句话 → R# / 验收 / 假设 / 锁
references/design-playbook.md     # 电源预算 / 选型 / 风险 / 测试
references/build-with-easyeda.md  # EasyEDA CLI/Source API 工作流
references/verification-and-handoff.md
references/incremental-change.md
examples/led-indicator-5v         # 端到端：一句愿望 → .eprj3 → 验证 → 报告
examples/usb-555-breathing-light   # 概念实例：愿望 → 规格 → 方案（尚未建板）
tools/make_demo_video.py            # 生成 docs/demo.mp4
tools/rebuild_eprj3_from_epru.py    # 由导出的 full source 重建本地 .eprj3（示例）
tests/test_wishctl.py
```

## 快速试用

在仓库根目录：

```bash
python scripts/wishctl.py new "我想做一个 USB 5V 供电的 555 呼吸灯板" --dir wishes/555-breath
python scripts/wishctl.py add-req wishes/555-breath --text "..." --accept "..."
python scripts/wishctl.py lock wishes/555-breath "输入只用 USB 5V，不做市电"
python scripts/wishctl.py gate wishes/555-breath
python scripts/wishctl.py status wishes/555-breath
```

端到端实例见 [examples/led-indicator-5v](examples/led-indicator-5v/)：真的用 EasyEDA CLI / Source API 建了
可编辑 `.eprj3`（原理图 + PCB），重新打开回读网表，SCH/PCB DRC strict=true、ratlines=0，
EPRJ Doctor 0 error/0 warning，官方 format.validate 0 error/0 warning；
导出 Gerber + pick-and-place + BOM；**未打样、未实测**。
概念实例见 [examples/usb-555-breathing-light](examples/usb-555-breathing-light/)（只有 spec/design，未建 .eprj3）。

## 依赖（按需）

- 本机 **嘉立创EDA专业版** 的 CLI (`lceda-pro`，v4.1.70+) 与 `easyeda-cli` skill —— 用来建/改 `.eprj3`。
- **EPRJ Doctor**：<https://github.com/qaq1986/eprj-doctor>（`python -m eprj_doctor` 可调用；`wishctl verify --doctor-home <repo>` 也能指定）。
- 可选：`easyeda-format` skill / `doc format` 参考。

## 验证

```bash
python -m unittest discover -s tests -v
```

`wishctl verify` 会调用 EPRJ Doctor，并把 JSON/Markdown 报告存到 `<wish>/evidence/`；`gate` 会拦住没有验收方式或没有锁定约束的愿望。
加 `--official` 会同时调用 `lceda-pro format validate` 并把官方结果并入同一份 evidence。

## 诚实边界

- 本仓库是 **v0.3 的 skill 契约与 helper**；`led-indicator-5v` 已到原理图+PCB+Gerber 静态验证，**没有打样/实测**。
- 不做市电、锂电池充电等高风险设计；小功率 USB 5V 起步。
- 不会伪造器件参数/库存、测试结果或“已通过 DRC”。
- 许可证：[MIT](LICENSE)
