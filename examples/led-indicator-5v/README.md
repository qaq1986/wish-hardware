# 端到端最小验证例 — 5V 红色 LED 指示灯模块

一句愿望：

> 「我想做一个 5V 供电的红色 LED 指示灯模块：2P 2.54mm 排针输入，1kΩ 限流电阻，0603 红色 LED。」

这个例子走完了 Wish Hardware 的整条最小闭环：

1. `wish.md` → `spec.md`：1 句愿望拆成 4 条可测需求 + 假设 + 锁
2. `design.md`：R1=1kΩ、LED1=KT-0603R、J1=2P 2.54mm 排针；计算约 2.6–3.2 mA
3. `hardware/led-indicator-5v.eprj3/`：**真的用 EasyEDA CLI / Source API 建出的可编辑工程**
   （Board `WishBoard`、Schematic1/P1、PCB1：3 器件、3 网络、板框、5 段走线）
4. 用 `lceda-pro open --path ... --headless true` **重新打开本地工程**：
   - `SCH_Drc.check(strict=true)` → **true**
   - `PCB_Drc.check(strict=true)` → **true**；`getRatlines` → **total=0**
   - 网表：R1.1=VIN_5V，R1.2=LED_A，LED1.1=LED_A，LED1.2=GND，J1.1=VIN_5V，J1.2=GND
5. `evidence/eprj-doctor.json`：EPRJ Doctor **0 error / 0 warning / 0 info**
6. 官方 format.validate（EPRJ Doctor `--official`，strict）：**0 error / 0 warning / 2 info**，`value.ok:true`
7. 导出 `exports/wish-bom.csv`、`wish-netlist.json`、`led-indicator-5v-gerber.zip`（13 文件）、
   `led-indicator-5v-pick-and-place.xlsx`、`pcb-info.txt` 与 `screenshots/`
8. `state.json` 的 `stage = verify-passed`

## 注意：这是一个“最小验证例”，不是打样完成品

- **没有打样、没有实测**：R3（5V 点亮 / 2–4mA）是理论计算，状态是“未测”。
- **没有 3D/外壳、热/EMC 设计、反接/ESD/过压保护**；PCB 测试点覆盖 0%。
- PCB 为 2 层，只有顶层走线；板框 1040×480 mil（26.4×12.2 mm），线宽 20 mil。
- 这个 `.eprj3` 是从在线生成后的导出源码重建的；重建后已经实际用 `lceda-pro open --path` 成功打开、
  回读网表/DRC，并在重开后确认 5 段走线仍在、ratline=0。
- 修复过编辑器生成的 legacy schema 缺失字段与 2 个 warning，最终官方 strict 校验为 0 error / 0 warning。

## 复跑检查

```bash
python scripts/wishctl.py status examples/led-indicator-5v
python scripts/wishctl.py gate examples/led-indicator-5v
python scripts/wishctl.py verify examples/led-indicator-5v \
  --project examples/led-indicator-5v/hardware/led-indicator-5v.eprj3 \
  --doctor-home ../eprj-doctor --official
```

演示视频（33 秒）：[../../docs/demo.mp4](../../docs/demo.mp4)
