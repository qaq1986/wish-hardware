# 交付报告 — led-indicator-5v

## 愿望

> 「我想做一个 5V 供电的红色 LED 指示灯模块：2P 2.54mm 排针输入，1kΩ 限流电阻，0603 红色 LED。」

## 假设 / 锁（Assumptions / Locks）

- 输入只用 5V：2P 2.54mm 排针，J1 pin1=5V，pin2=GND。
- R1=1kΩ 0603，LED1=红色 0603；无 MCU、无固件。
- 本版不做反接保护，也未做 PCB 布局/走线/打样。

## 需求 → 证据对应表

| R# | 需求 | 验收方式 | 状态 | 证据 |
|---|---|---|---|---|
| R1 | J1 电源输入：pin1=5V，pin2=GND | 网表 net + SCH_Drc 严格检查 | **静态检查通过** | `SCH_Drc.check(true,false,false)` 返回 `true`；网表 J1.1=VIN_5V、J1.2=GND（`evidence/eprj-doctor.json`、`exports/wish-netlist.json`） |
| R2 | VIN_5V → R1(1kΩ) → LED1 阳极 → 阴极 GND | 回读网表 | **静态检查通过** | 网表：R1.1=VIN_5V，R1.2=LED_A，LED1.1=LED_A，LED1.2=GND；器件位号/料号见 `exports/wish-bom.csv` |
| R3 | 5V 时红色 0603 LED1 点亮，电流约 2.6–3.2mA | 实物接 5V，串电流表 | **未实测**（仅理论计算） | 无实物证据；`design.md` 中计算 I=(5−Vf)/1kΩ |

## 实际验证

- **EPRJ Doctor**：`summary = {error:0, warning:0, info:0}`，`findings=[]`（`evidence/eprj-doctor.json`、`evidence/eprj-doctor.md`）。
- **官方 format.validate**（EPRJ Doctor `--official` 汇总）：`error:0, warning:3, info:2`，顶部 `value.ok:true`。
  - 2 个 warning：重建的 SCH_PAGE / PCB 文档缺 CANVAS 默认段（可正常打开）。
  - 1 个 warning：BLOB 段内存在 1 处换行（不影响结构）。
  - 2 个 info：单文件校验时跨文档引用不可验证；整工程打开后正常。
- **本地 .eprj3 回读**：`lceda-pro open --path ...led-indicator-5v.eprj3 --headless true` 成功；回读 3 个器件与 3 个网络；`SCH_Drc.check(strict=true, userInterface=false, includeVerboseError=false)` → `true`。
- **EasyEDA Source API**：`sch_SourcePrimitiveComponent.add` 放置 R1 / LED1 / J1；`sch_SourcePrimitiveWire.add` 画 VIN_5V / LED_A / GND 三组导线。器件来自 EasyEDA 库，查得 LCSC 料号 C21190、C2286、C2932679。

## 交付物

- 可编辑工程：`hardware/led-indicator-5v.eprj3/`（含 Board `WishBoard`、Schematic1(P1)、PCB1 空文档）
- 导出：[exports/wish-bom.csv](exports/wish-bom.csv)、[exports/wish-netlist.json](exports/wish-netlist.json)
- 截图：[screenshots/schematic-zoom.png](screenshots/schematic-zoom.png)
- 验证报告：[evidence/eprj-doctor.json](evidence/eprj-doctor.json)、[evidence/eprj-doctor.md](evidence/eprj-doctor.md)
- 完整工程源码快照：[evidence/wish-project-full.epru](evidence/wish-project-full.epru)

## 未验证 / 未做 / 已知限制

- **未打样、未实测亮度/电流**；R3 未验证。
- **未做 PCB 布局、走线、Gerber、3D、外壳**；PCB 为空文档。制造文件只到 BOM + 网表。
- 未做反接/ESD/过压保护；不能把本设计当成可直接接错线的“防呆模块”。
- 官方校验仍有 3 个非阻塞 warning（如上述）；`value.ok:true`、0 error。

## 证据目录约定

`evidence/commands.log` 记录 `wishctl verify` 的两次实际调用（一次普通、一次 `--official`）。
`evidence/official-validate-*.json` 是手动调用官方 validator 的原始输出；`evidence/eprj-doctor.json` 是最终验证的汇总。
