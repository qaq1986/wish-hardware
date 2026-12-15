# Worked example — USB 5V 555 呼吸灯

用户的**一句话**：

> 「我想做一个 USB 5V 供电的 555 呼吸灯板，板子 ≤ 30×30 mm，带电源指示灯。」

本目录展示 `wish-hardware` 的第一段流程：

- `wish.md` — 保留用户原话
- `spec.md` — 1 个愿望被拆成 4 条可测需求 + 显式假设 + 3 条锁定约束
- `design.md` — 初步方案、Timing 计算、电源预算、风险、测试计划
- `BOM.csv` — 位号、选型、关键规格、状态（全部为“待确认”，因为还没查供应商/实测）
- `state.json` — wishctl 记录的需求、锁、决策

## 它证明了什么

- 一句愿望可以在**不追问一堆问题**的情况下变成可检查、可执行的需求和方案。
- 它还**没有**生成 `.eprj3` 工程、没有打样、没有测量 —— `spec.md` 和 `design.md` 里都明确写了。
- 下一步（由 agent 接着做）：安装/确认 `lceda-pro`，创建 `.eprj3`，按 `design.md` 建立原理图，跑 EPRJ Doctor 与官方 format.validate，把结果写入 `evidence/`。

## 复现状态

```bash
python scripts/wishctl.py gate examples/usb-555-breathing-light
python scripts/wishctl.py status examples/usb-555-breathing-light
```
