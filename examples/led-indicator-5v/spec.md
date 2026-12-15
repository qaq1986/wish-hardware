# 需求规格 — led-indicator-5v

> 一句话愿望：「我想做一个 5V 供电的红色 LED 指示灯模块：2P 2.54mm 排针输入，1kΩ 限流电阻，0603 红色 LED。」

> 状态：**已生成并在 EasyEDA 中打开的 .eprj3；EPRJ Doctor 0 findings；官方 format.validate 0 error / 3 warning；未打样、未实测。**

## 假设（Assumptions）

- 2P 排针：pin1 = 5V，pin2 = GND；按丝印连接，本版不做反接保护。
- 只用 5V 输入；无 MCU、无固件、无开关、无调光。
- 本次只做原理图级最小可行设计；PCB 文档存在但尚未布局/走线，不做外壳。
- LED 0603 红色，Vf 1.8–2.4V（C2286 数据手册）。

## 需求与验收

| 编号 | 需求陈述 | 验收方式（条件 → 可观察结果） | 优先级 |
|---|---|---|---|
| R1 | J1 为 2P 2.54mm 排针电源输入：pin1=5V，pin2=GND | 网表：J1.1 与 R1.1 同属 VIN_5V；J1.2 与 LED1.2 同属 GND；SCH_Drc.check(strict=true) 通过 | must |
| R2 | VIN_5V → R1(1kΩ) → LED1 阳极；LED1 阴极 → GND | 网表：R1.1=VIN_5V, R1.2=LED_A; LED1.1=LED_A, LED1.2=GND | must |
| R3 | 5V 供电时红色 0603 LED1 点亮，电流约 2.6–3.2mA | 实物 5V 实测 LED 可见、串表电流 2–4mA（尚未实测，仅计算） | must |

## 非目标（Non-goals）

- 反接保护、过压/ESD/浪涌保护。
- PCB 布局走线、Gerber、3D/外壳。
- 亮度控制、PWM、MCU、无线。
- 量产验证、认证、热设计。

## 锁定的约束（Locks）

- 只用 5V 输入；输入接口 2P 2.54mm 排针，pin1=5V pin2=GND。
- R1=1kΩ 0603，LED1=红色 0603。
- 无 MCU、无固件；本版不做反接保护。

## 备注

这是 Wish Hardware 的**端到端最小验证例**：一句愿望 → 可测 R# → 实际 .eprj3 → 两层验证 → 报告。R1/R2 有静态检查证据；R3 只是理论估算，**未打样、未实测**，不能写成已验证。
