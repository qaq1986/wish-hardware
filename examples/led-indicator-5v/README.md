# 端到端最小验证例 — 5V 红色 LED 指示灯模块

一句愿望：

> 「我想做一个 5V 供电的红色 LED 指示灯模块：2P 2.54mm 排针输入，1kΩ 限流电阻，0603 红色 LED。」

这个例子走完了 Wish Hardware 的整条最小闭环：

1. `wish.md` → `spec.md`：1 句愿望拆成 3 条可测需求 + 假设 + 锁
2. `design.md`：R1=1kΩ、LED1=KT-0603R、J1=2P 2.54mm 排针；计算约 2.6–3.2 mA
3. `hardware/led-indicator-5v.eprj3/`：**真的用 EasyEDA CLI / Source API 建出的可编辑工程**
   （Board `WishBoard`、Schematic1/P1、3 个器件 R1 LED1 J1、3 组网络 VIN_5V / LED_A / GND）
4. 用 `lceda-pro open --path ... --headless true` **重新打开这个本地工程**，回读网表并跑 `SCH_Drc.check(strict=true)` → **true**
5. `evidence/eprj-doctor.json`：EPRJ Doctor **0 error / 0 warning**
6. 官方 format.validate（经 EPRJ Doctor `--official` 汇总）：**0 error / 3 warning / 2 info**，`value.ok:true`
7. 导出 `exports/wish-bom.csv`、`exports/wish-netlist.json` 与 `screenshots/schematic-zoom.png`
8. `state.json` 的 `stage = verify-passed`

## 注意：这是一个“最小验证例”，不是完成品

- **只做到原理图**：PCB1 还是空文档；没有布局/走线/Gerber/3D/外壳。
- **没有打样、没有实测**：R3（5V 点亮 / 2–4mA）是理论计算，状态是“未测”。
- **没有反接 / ESD / 过压保护**。
- 官方 validator 还有 3 个非阻塞 warning（缺 CANVAS 默认段、BLOB 内嵌换行），详见 `report.md`。
- 这个 `.eprj3` 是由在线生成后的导出源码重建的；重建后已经实际用 `lceda-pro open --path` 成功打开并回读验证。

## 复跑检查

```bash
python scripts/wishctl.py status examples/led-indicator-5v
python scripts/wishctl.py gate examples/led-indicator-5v
python scripts/wishctl.py verify examples/led-indicator-5v \
  --project examples/led-indicator-5v/hardware/led-indicator-5v.eprj3 \
  --doctor-home ../eprj-doctor --official
```

演示视频（33 秒）：[../../docs/demo.mp4](../../docs/demo.mp4)
