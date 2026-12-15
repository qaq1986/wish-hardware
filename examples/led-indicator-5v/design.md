# 方案与选型 — led-indicator-5v

> 状态：**原理图级最小可行设计**，已在嘉立创EDA专业版中以 `.eprj3` 打开并回读网表。
> **未打样、未实测**；PCB 目前是空的关联文档，没有布局/走线。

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
| D4 | 三网络：VIN_5V / LED_A / GND，端点与引脚坐标完全一致 | 用 Source API 写线时不做自动吸附，必须自己保证端点重合 | 只做了原理图；没有 PCB 走线 |

## 3. 电源预算

| 负载 | 电压 | 典型/最大电流 | 说明 |
|---|---:|---:|---|
| R1 + LED1 | 5 V | — | `I = (5 − Vf)/1kΩ` → Vf=1.8–2.4V 时约 **2.6–3.2 mA** |
| R1 功耗 | — | 约 2.6–3.2 mW | 远小于 100mW 额定 |
| J1 额定 | 3A | — | 完全够用 |
| 合计（5V 侧） | 5V | 约 3 mA | 本设计只做指示 |

说明：这是未计 LED 温度/批次差异的初步计算，R3 的实测还没有做。

## 4. BOM / 选型

见 [BOM.csv](BOM.csv) 与 EasyEDA 实际导出的 [exports/wish-bom.csv](exports/wish-bom.csv)。
选用的器件：
- R1：C21190 — UNI-ROYAL 0603WAF1001T5E 1kΩ ±1% 100mW 0603（Basic Part）
- LED1：C2286 — KENTO KT-0603R 红灯 0603，Vf 1.8–2.4V，20mA
- J1：C2932679 — kinghelm KH-2.54FH90-1X2P-H8.5，1x2P 2.54mm 弯插母座

所有器件的供应商料号、封装、数据手册链接来自 EasyEDA 库的 `otherProperty` 记录（本次实际查得，不是编造）。

## 5. 已做的实现（EasyEDA CLI — Source API）

- 工程：`wish-555-breathing-light` 这个在线工程前身名 → 本地重建为 `led-indicator-5v.eprj3`，
  含 Board `WishBoard`、Schematic `Schematic1`、Page `P1`、关联 PCB `PCB1`。
- 在 P1 上放置 3 个器件并画 3 组导线（各导线组设置 net 名）：
  - R1：`0603WAF1001T5E`，位置 (100,100)，位号 R1。
  - LED1：`KT-0603R`，位置 (150,100)，位号 LED1；pin1=A（阳极）、pin2=K（阴极）。
  - J1：`KH-2.54FH90-1X2P-H8.5`，位置 (50,100)，位号 J1。
  - VIN_5V：J1.1 → R1.1；LED_A：R1.2 → LED1.A；GND：LED1.K → J1.2。
- `SCH_Drc.check(strict=true, userInterface=false, includeVerboseError=false)` → **true**
- `SCH_Netlist.getNetlist()` 回读：3 个器件；连接关系与上面一致。

## 6. 验证与已知限制

- **EPRJ Doctor**：0 error / 0 warning（`evidence/eprj-doctor.json`）。
- **官方 format.validate**（`--official` 汇总）：**0 error / 3 warning / 2 info**，`value.ok=true`。
  - 2 个 `COMPANION_MISSING`：手工作品中 SCH_PAGE 与 PCB 文档缺 CANVAS 默认段（不阻止打开）。
  - 1 个 `RAW_NEWLINE_OR_GLUED`：BLOB 段内嵌换行（不影响结构）。
  - 2 个 `REF_UNVERIFIABLE` info：单文件校验时跨文档引用不可验证（整工程已通过）。
- 打开验证：用 `lceda-pro open --path ... --headless true` 打开重建 .eprj3 后，回读到同样的 3 个器件、3 网络、DRC true。
- **未做/未验证**：PCB 布局、走线、Gerber、3D、打样、实测亮度/电流、反接/ESD 保护、热/EMC。

## 7. 测试 / 验收计划

| R# | 测试 | 通过条件 | 证据 / 当前状态 |
|---|---|---|---|
| R1 | 网表与 SCH_Drc | J1.1–R1.1=VIN_5V；J1.2–LED1.2=GND；DRC true | 静态检查通过（见 evidence） |
| R2 | 网表 | R1.1=VIN_5V, R1.2=LED_A, LED1.1=LED_A, LED1.2=GND | 静态检查通过（见 evidence） |
| R3 | 实物：5V 接 J1，串电流表 | LED 可见；2–4mA | **未实测**（仅计算 2.6–3.2mA） |
