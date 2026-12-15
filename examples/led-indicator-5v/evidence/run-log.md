# 运行记录摘要 — led-indicator-5v

这是实际做过的步骤，供复核；机器读数在各 JSON 里。时间均为 2026-12-15（UTC 时间见文件）。

1. `lceda-pro open --headless true` → 获得 session；`dmt_Project.createProject` 建立在线工程。
2. `dmt_Board.createBoard()` → 得到 Board1/Schematic1(P1)/PCB1；清理多余的重复 Board1 / 文档。
3. 读取 `lib_Device.getByLcscIds`：
   - C21190 → 0603WAF1001T5E，1kΩ ±1% 100mW 0603
   - C2286 → KT-0603R，红色 0603，Vf 1.8–2.4V
   - C2932679 → KH-2.54FH90-1X2P-H8.5，2P 2.54mm 排针
4. `sch_SourcePrimitiveComponent.add` ×3（R1 / LED1 / J1），得到 primitiveId。
5. `sch_SourcePin.getGeometry` 读引脚坐标，`sch_SourcePrimitiveWire.add` ×3：
   - VIN_5V: J1.1 → R1.1
   - LED_A: R1.2 → LED1.1(A)
   - GND: LED1.2(K) → J1.2
6. `sch_Document.waitForAllDocsConsistent` → `sch_Netlist.getNetlist()` → `SCH_Drc.check(true,false,false)` = **true**。
7. `sys_FileManager.getDocumentSource` / `getProjectFile` / `sch_ManufactureData.getBomFile` → 导出源、epro2、BOM；`sch_ManufactureData.getPngFile` → 原理图截图。
8. 在线模式不会直接落 .eprj3，因此用 `evidence/wish-project-full.epru` 重建本地 folder-format project（`tools/rebuild_eprj3_from_epru.py`），写 manifest 并合并 self-contained `P1.esch2`。
9. 关闭原 session，`lceda-pro open --path .../led-indicator-5v.eprj3 --headless true` 成功；等加载后回读：
   - 3 器件 R1/LED1/J1；连接 = VIN_5V:{J1.1,R1.1}, LED_A:{R1.2,LED1.1}, GND:{LED1.2,J1.2}
   - `SCH_Drc.check(true,false,false)` = **true**
10. `wishctl.py verify ... --doctor-home ... --official` → 当时 EPRJ Doctor 0/0/0 + official 0 error / 3 warning / 2 info，退出 0，`state.stage=verify-passed`（**中间历史**；后来已修复这些 warning，最终见 16–18）。
11. 重新 `open --path` 本地工程，打开 PCB 文档，`pcb_Document.importChanges('29ad…', true)` → PCB 上出现 3 个封装（R1/LED1/J1），初始一排。
12. `pcb_PrimitiveComponent.modify`：J1 (180,−350) 转 180°，R1 (600,−350) 0°，LED1 (1000,−350) 转 180°。
13. `pcb_MathPolygon.createPolygon` + `pcb_PrimitivePolyline.create(..., layer=11 BOARD_OUTLINE, ...)`: 板框 (60,−580)→(1100,−580)→(1100,−100)→(60,−100)→闭合 → 1040×480 mil (26.4×12.2 mm)。
14. `pcb_PrimitiveLine.create` ×5，layer=1，lineWidth=20，net：VIN_5V 1 段、LED_A 1 段、GND 3 段。保存后 `PCB_Drc.check(true,false,false)=true`、`getRatlines.total=0`。
15. 重开工程时发现 GND 竖段没持久化（DRC false，ratline 1）；重加 (130,−500)→(130,−350)，等待后 save；再关/开：`PCB_Drc.check` true、ratlines total=0、PrimitiveLine 5 段仍全在。
16. 编辑器保存后，官方 format.validate 曾报 5 个 legacy 必填字段缺失（`preferenceConfig`、`display` 各）和 2 warning。补 `preferenceConfig="user"`、`display=true`、页内 CANVAS 记录与 BLOB 行尾 `|`，之后 strict 官方校验 **0 error / 0 warning / 2 info**。
17. `pcb_ManufactureData.getGerberFile` → `exports/led-indicator-5v-gerber.zip`（13 文件含 GTL/GBL/丝印/钢网/板框/钻孔）；`getPickAndPlaceFile` → xlsx；`getBomFile` → pcb-bom.csv；`getPcbInfoFile` → pcb-info.txt。
18. 重新导出最终 epro2/epru 快照；最终 `wishctl verify --official` → EPRJ Doctor 0/0/0，官方 0/0/2 info，退出 0，`state.stage=verify-passed`。

**没有运行过的**：打样、实物通电、电流表测量；3D 查看、外壳、EMC/热/ESD 测试。
