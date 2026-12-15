# 交付报告 — led-indicator-5v

## 愿望

> 「我想做一个 5V 供电的红色 LED 指示灯模块：2P 2.54mm 排针输入，1kΩ 限流电阻，0603 红色 LED。」

## 假设 / 锁（Assumptions / Locks）

- 输入只用 5V：2P 2.54mm 排针，J1 pin1=5V，pin2=GND。
- R1=1kΩ 0603，LED1=红色 0603；无 MCU、无固件。
- 本版不做反接保护；已做原理图 + PCB 布局/走线；**未打样、未实测**。

## 需求 → 证据对应表

| R# | 需求 | 验收方式 | 状态 | 证据 |
|---|---|---|---|---|
| R1 | J1 电源输入：pin1=5V，pin2=GND | 网表 net + SCH_Drc 严格检查 | **静态检查通过** | `SCH_Drc.check(true,false,false)` → `true`；网表 J1.1=VIN_5V、J1.2=GND（`evidence/eprj-doctor.json`、`exports/wish-netlist.json`） |
| R2 | VIN_5V → R1(1kΩ) → LED1 阳极 → 阴极 GND | 回读网表 | **静态检查通过** | 网表：R1.1=VIN_5V，R1.2=LED_A，LED1.1=LED_A，LED1.2=GND；位号/料号见 `exports/wish-bom.csv` |
| R3 | 5V 时红色 0603 LED1 点亮，电流约 2.6–3.2mA | 实物接 5V，串电流表 | **未实测**（仅理论计算） | 无实物证据；`design.md` 中计算 I=(5−Vf)/1kΩ |
| R4 | PCB 完成布局/走线，导出 Gerber 与贴片资料 | `PCB_Drc.check(strict=true)`、ratline=0、制造文件可读 | **静态检查通过** | PCB DRC=true，ratlines total=0，5 段走线 + 1 条板框；`exports/led-indicator-5v-gerber.zip`、`...pick-and-place.xlsx`、`pcb-info.txt` |

## 实际验证

- **EPRJ Doctor**：`summary = {error:0, warning:0, info:0}`，`findings=[]`（`evidence/eprj-doctor.json`、`evidence/eprj-doctor.md`）。
- **官方 format.validate**（EPRJ Doctor `--official`，strict，lenient=false）：`error:0, warning:0, info:2`。两条 info 只是单文件校验时的跨文档引用提示；工程已实际打开并回读。
- **本地 .eprj3 回读**：`lceda-pro open --path ...led-indicator-5v.eprj3 --headless true` 成功。
  - 3 个器件与 3 个网络回读为：R1.1=VIN_5V，R1.2=LED_A，LED1.1=LED_A，LED1.2=GND，J1.1=VIN_5V，J1.2=GND。
  - `SCH_Drc.check(true,false,false)` → **true**。
  - 打开 PCB 文档后：`PCB_Drc.check(true,false,false)` → **true**；`getRatlines` → **total=0**。
- **PCB 布局**：板框 1040 × 480 mil（26.4 × 12.2 mm，4 个角点封闭折线）。
  - J1 在 (180, −350) mil，rotation 180；R1 在 (600, −350) mil；LED1 在 (1000, −350) mil，rotation 180。
  - 顶层 5 段走线（线宽 20 mil）：VIN_5V 1 段（J1.1→R1.1）、LED_A 1 段（R1.2→LED1.1）、GND 3 段绕线（LED1.2→下方→J1.2）。
  - `pcb-info.txt`：3 器件 / 3 网络 / 未布线 0 / 导线长 1880.6 mil / 过孔 0。
- **EasyEDA Source API**：`sch_SourcePrimitiveComponent.add` ×3、`sch_SourcePrimitiveWire.add` ×3、`pcb_Document.importChanges(force)`、`pcb_PrimitiveComponent.modify` ×3、`pcb_PrimitivePolyline.create`（板框）、`pcb_PrimitiveLine.create` ×5。
- 修复记录：编辑后官方校验曾报 5 个 legacy 必填字段（`PREFERENCE.preferenceConfig`、4 个 `PRIMITIVE.display`）和 2 个 warning（SCH_PAGE 缺 CANVAS、BLOB 缺行尾 `|`）。已补齐字段/CANVAS 和行尾终止符，当前 strict 校验为 **0 error / 0 warning**。补 GND 竖段后已重新打开验证 ratline=0。
- **EasyEDA 器件库**：R1 C21190、LED1 C2286、J1 C2932679。

## 交付物

- 可编辑工程：`hardware/led-indicator-5v.eprj3/`（Board `WishBoard`、Schematic1/P1、PCB1 已布局/走线）
- 原理图源：`hardware/led-indicator-5v.eprj3/sch/Schematic1/P1.esch2`
- PCB 源：`hardware/led-indicator-5v.eprj3/pcb/PCB1.epcb2`
- 导出：
  - [exports/wish-bom.csv](exports/wish-bom.csv)（3 行器件 BOM）与 [exports/pcb-bom.csv](exports/pcb-bom.csv)
  - [exports/wish-netlist.json](exports/wish-netlist.json)
  - [exports/led-indicator-5v-gerber.zip](exports/led-indicator-5v-gerber.zip)（13 个文件：Top/Bottom copper、silk、mask、paste、outline、drill PTH、飞针测试 JSON 等）
  - [exports/led-indicator-5v-pick-and-place.xlsx](exports/led-indicator-5v-pick-and-place.xlsx)（J1/LED1/R1，含 Mid X/Y、Rotation）
  - [exports/pcb-info.txt](exports/pcb-info.txt)
- 截图：[screenshots/schematic-zoom.png](screenshots/schematic-zoom.png)、[screenshots/schematic-circuit.png](screenshots/schematic-circuit.png)
- 验证报告：[evidence/eprj-doctor.json](evidence/eprj-doctor.json)、[evidence/eprj-doctor.md](evidence/eprj-doctor.md)
- 完整工程源码快照：[evidence/wish-project-full.epru](evidence/wish-project-full.epru)（导出并经官方校验：0 error / 0 warning）
- `state.json`：`stage = verify-passed`，`last_verification.official_checked = true`，`official_error = 0`。

## 未验证 / 未做 / 已知限制

- **未打样、未实测亮度/电流**；R3 未验证。
- **未做 3D、外壳、结构件、热/EMC/ESD/反接保护**。PCB 测试点覆盖为 0（pcb-info），没有加测试点。
- 板为 2 层，当前只用了顶层走线；底板没有丝印/装配内容。
- 本设计不能当作可直接接错线的“防呆模块”。

## 证据目录约定

`evidence/commands.log` 记录 `wishctl verify` 的多次实际调用（含 `--official` 与早期一次 `--official-lenient` 诊断调用；最终 state 来自 strict 运行）。
`evidence/official-validate-*.json` 是手动调用官方 validator 的原始输出；`evidence/eprj-doctor.json` 是最终验证的汇总。
