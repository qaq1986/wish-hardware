# 方案与选型 — led-indicator-5v

> 状态：**原理图 + PCB 最小可行设计**，已在嘉立创EDA专业版中以 `.eprj3` 打开并回读网表/DRC。
> **未打样、未实测**。PCB 已完成布局、顶层走线、板框和制造文件导出（无 3D/外壳）。

## 1. 系统框图与信号流

```
J1.1 (5V) ── VIN_5V ── R1 1kΩ ── LED_A ── LED1.A(阳极) ── LED1.K(阴极) ── GND ── J1.2
```

- 输入：J1，2P 2.54mm 排针（pin1=5V，pin2=GND）。
- 限流：R1 = 1kΩ 0603。
- 负载：LED1 红色 0603（Vf 1.8–2.4V）。
- 设计为**纯硬件指示**，没有 MCU/固件。

## 2. 关键决策（Decision log）

| ID | 决定 | 理由 | 风险/限制 |
|---|---|---|---|
| D1 | J1 = KH-2.54FH90-1X2P-H8.5（C2932679） | 2P 2.54mm 弯插母座，LCSC 可查 | 未做防反接 |
| D2 | R1 = 0603WAF1001T5E（C21190），1kΩ ±1%，0603，100mW | 通用 Basic Part，阻值符合愿望 | 电流只有约 3mA，属于指示灯亮度 |
| D3 | LED1 = KT-0603R（C2286）红色 0603 | 符合“红色 0603 LED”，Vf 1.8–2.4V | 亮度未实测 |
| D4 | 三网络 VIN_5V / LED_A / GND，端点与引脚坐标完全一致 | 用 Source API 写线时不做自动吸附 | 需按网表/Drc 回读验证 |
| D5 | PCB 2 层，板框 1040×480 mil（26.4×12.2 mm）；三个器件在 y=−350 mil 一排，J1/LED1 旋转 180° | 最短路径、同排布便于直连；J1 的 5V 靠内 | 只用了顶层铜；无测试点 |
| D6 | 顶层走线 20 mil，GND 走底部绕行 | 电流约 3 mA，线宽裕量很大 | 无过孔/无底层布线 |

## 3. 电源预算

| 负载 | 电压 | 典型/最大电流 | 说明 |
|---|---:|---:|---|
| R1 + LED1 | 5 V | — | `I = (5 − Vf)/1kΩ` → Vf=1.8–2.4V 时约 **2.6–3.2 mA** |
| R1 功耗 | — | 约 2.6–3.2 mW | 远小于 100mW 额定 |
| J1 额定 | 3A | — | 完全够用 |
| 合计（5V 侧） | 5V | 约 3 mA | 本设计只做指示 |

说明：这是未计 LED 温度/批次差异的初步计算，R3 的实测还没有做。

## 4. BOM / 选型

见 [BOM.csv](BOM.csv) 与 EasyEDA 实际导出的 [exports/wish-bom.csv](exports/wish-bom.csv)、[exports/pcb-bom.csv](exports/pcb-bom.csv)。

- R1：C21190 — UNI-ROYAL 0603WAF1001T5E 1kΩ ±1% 100mW 0603（Basic Part）
- LED1：C2286 — KENTO KT-0603R 红灯 0603，Vf 1.8–2.4V，20mA
- J1：C2932679 — kinghelm KH-2.54FH90-1X2P-H8.5，1x2P 2.54mm 弯插母座

所有器件的供应商料号、封装、数据手册链接来自 EasyEDA 库的 `otherProperty` 记录。

## 5. 已做的实现（EasyEDA CLI — Source / PCB API）

- 工程：本地 `.eprj3` 含 Board `WishBoard`、Schematic `Schematic1`（P1）、PCB `PCB1`。
- 原理图：放置 3 个器件（R1/LED1/J1）并画 VIN_5V / LED_A / GND 三组导线；
  `SCH_Drc.check(true,false,false)` → **true**；`SCH_Netlist.getNetlist()` 回读连接一致。
- PCB：`pcb_Document.importChanges(force=true)` 把器件从原理图带入 PCB，然后：
  - 移动/旋转：J1 (180, −350) 180°；R1 (600, −350) 0°；LED1 (1000, −350) 180°（单位 mil）。
  - 板框：`pcb_PrimitivePolyline.create`（BOARD_OUTLINE=11，线宽 10 mil）——矩形 (60,−580)→(1100,−580)→(1100,−100)→(60,−100)→闭合，**1040×480 mil（26.4×12.2 mm）**。
  - 走线：`pcb_PrimitiveLine.create` 5 段、线宽 20 mil，全部 top 层：
    - VIN_5V：(230,−350) → (570.3,−350)（J1.1→R1.1）
    - LED_A：(629.7,−350) → (970.5,−350)（R1.2→LED1.1）
    - GND：(1029.5,−350)→(1029.5,−500)→(130,−500)→(130,−350)（LED1.2→下方→J1.2）
  - `PCB_Drc.check(true,false,false)` → **true**；`getRatlines({limit:200}).total` → **0**（重开工程后再次确认）；5 条线路全部持久化。
  - `pcb-info.txt`：3 器件 / 3 网络 / 未布线 0 / 线长 1880.6 mil / 过孔 0 / 测试点覆盖 0%。
- 修复记录：编辑器保存后，官方校验曾报 5 个 legacy 必填字段错误（`PREFERENCE.preferenceConfig`、4 个 `PRIMITIVE.display`）和 2 warning（SCH_PAGE 缺 CANVAS、BLOB 行尾缺 `|`）。已补上（`display=true`，`preferenceConfig="user"`，补 CANVAS 记录，补 BLOB 行尾 `|`），并重新打开确认功能与连通性未受影响。

## 6. 验证与已知限制

- **EPRJ Doctor**：0 error / 0 warning / 0 info（`evidence/eprj-doctor.json`）。
- **官方 format.validate**（`--official` 汇总，strict，lenient=false）：**0 error / 0 warning / 2 info**（info 为单文件校验中的跨文档引用提示）。
- **打开验证**：`lceda-pro open --path ...led-indicator-5v.eprj3 --headless true` 成功；回读 3 个器件、3 个网络；SCH_Drc=true；PCB DRC=true；ratlines total=0。
- **未做/未验证**：打样、实物通电、亮度/电流测量；3D、外壳、热/EMC/ESD/反接保护。

## 7. 测试 / 验收计划

| R# | 测试 | 通过条件 | 证据 / 当前状态 |
|---|---|---|---|
| R1 | 网表与 SCH_Drc | J1.1–R1.1=VIN_5V；J1.2–LED1.2=GND；DRC true | 静态检查通过（见 evidence） |
| R2 | 网表 | R1.1=VIN_5V, R1.2=LED_A, LED1.1=LED_A, LED1.2=GND | 静态检查通过（见 evidence） |
| R3 | 实物：5V 接 J1，串电流表 | LED 可见；2–4mA | **未实测**（仅计算 2.6–3.2mA） |
| R4 | PCB DRC/ratline/Gerber | 0 error、0 ratline、制造文件可读 | 静态检查通过（见 evidence） |
