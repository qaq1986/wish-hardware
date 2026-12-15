# EPRJ Doctor 体检报告

- 项目：`led-indicator-5v`
- 路径：`C:\Users\pc\Desktop\文档\wish-hardware\examples\led-indicator-5v\hardware\led-indicator-5v.eprj3`
- 生成时间（UTC）：2026-12-15T11:37:03+00:00
- 规则结果：**0 error · 0 warning**
- 结论：**未发现规则覆盖范围内的问题**

> 这是一份只读的静态规则体检，不替代嘉立创EDA 的 DRC、电气规则检查或人工评审。

## 统计

| 项 | 数量 |
|---|---:|
| 源文件 | 2 |
| 文档总数 | 16 |
| BLOB 文档 | 1 |
| DEVICE 文档 | 5 |
| FOOTPRINT 文档 | 3 |
| PCB 文档 | 1 |
| SCH_PAGE 文档 | 1 |
| SYMBOL 文档 | 5 |
| 原理图元件 | 4 |
| 导线组 | 3 |
| 导线线段 | 9 |

## 官方 format.validate（可选）

- CLI：`C:\Program Files\lceda-pro\lceda-pro.EXE`
- 文件：2 · error 0 · warning 3 · info 2 · lenient=False
- 类型：COMPANION_MISSING×2、REF_UNVERIFIABLE×2、RAW_NEWLINE_OR_GLUED×1

- [warning] COMPANION_MISSING PCB 文档段缺少 CANVAS — `pcb/PCB1.epcb2:0`
  - 建议：生成的格式应包含 DOCHEAD → CANVAS → 其他图元；缺 CANVAS 时编辑器使用缺省画布配置。
- [warning] COMPANION_MISSING SCH_PAGE 文档段缺少 CANVAS — `sch/Schematic1/P1.esch2:0`
  - 建议：生成的格式应包含 DOCHEAD → CANVAS → 其他图元；缺 CANVAS 时编辑器使用缺省画布配置。
- [warning] RAW_NEWLINE_OR_GLUED 检测到 1 处「不是记录终止符」的换行 — `sch/Schematic1/P1.esch2:0`
  - 建议：载荷里的真实换行必须转义为 \n；外部写者漏写行尾 "|" 会把两条记录粘在一起（解析端会校验式拆分）。

## 发现（0 条）

规则覆盖范围内未发现问题。

