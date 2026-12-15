# 验证、证据与交付报告

## 1. 验证顺序

1. **生成/修改文件的格式检查**：`lceda-pro format validate --file <file>`  
   看嵌套的 `value.ok`；`value.summary`、`value.problems` 才是真正结果。记录是否用了 `--lenient`。
2. **EPRJ Doctor 检查**：`python -m eprj_doctor check <project> --json --out evidence/eprj-doctor.md`  
   看 `summary.error / summary.warning` 与每条 finding 的 file/line/hint。`--official` 可把 1-2 的官方结果一并附加。
3. **（有 CLI 时）真实 editor 回读/导出**：保存后 `SCH_SourceDocument.waitForPersistReady` 后回读；导出 BOM；截图。没做就写没做。
4. **验收表回填**：逐条 R# 写“已测/未测/待打样”。静态检查不等于实物验收。
5. **限制清单**：未测试的电气条件（温度、瞬态、EMC、负载阶跃）、未打样、未做热设计…… 如实列。

### 退出码怎么读

- 0：本层检查无 error（不代表实物/安全通过）。
- 1：有 error → 修；不要把结果藏起来。
- 2：参数/路径错；3：辅助调用失败（例如官方 validator 不可用）。
- 只有**保存过的报告**才能被引用做证据；要写 `evidence/...` 相对路径。

## 2. 证据文件

至少保留：

- `evidence/commands.log`（`wishctl verify` 会追加时间与命令）
- `evidence/eprj-doctor.json`
- `evidence/eprj-doctor.md`
- 如用了官方：`evidence/official-validate-*.json` 或包含在 `eprj-doctor.json` 的 `official_validation`
- `screenshots/` 的截图文件（文件名要能对应条目）
- `exports/` 的文件 + 尺寸/大小（空文件不算）

**不许**：改数字、复制别项目的报告、把没有运行的命令写进 commands.log、把 warning 写成 pass。

## 3. report.md 的必须结构

```markdown
# 交付报告 — <slug>

## 愿望
<用户原话>

## 假设 / 锁（Assumptions / Locks）
- ...

## 需求→证据对应表

| R# | 需求 | 验收方式 | 状态 | 证据 |
|---|---|---|---|---|
| R1 | ... | ... | 已做静态检查 / 已测 / 未验证 / 未打样 | evidence/eprj-doctor.json：0 error；见 ... |

## 实际运行过的命令（摘要）
- ...

## 未验证 / 未做 / 已知限制
- ...

## 下一步（如果要继续）
- ...
```

状态只能使用：`已测`（有实物/仪器证据）、`静态检查通过`（只有文件/规则证据）、`未验证`、`未打样`、`未做`。不要含糊说“应该没问题”。

## 4. 交付清单

- [ ] `spec.md`（含每条 R# 验收）
- [ ] `design.md`（方案/选型/电源预算/风险）
- [ ] `BOM.csv`（来源/状态列）
- [ ] `.eprj3` 工程（如已完成；否则说明停在哪）
- [ ] `evidence/` 有真实报告
- [ ] `report.md` 有愿望→需求→证据→限制
- [ ] 未实现的写了未实现；没有虚报“已通过”或“已制造”
