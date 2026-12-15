# 原工程增量改版

用户追加或改变需求时，“复制一份重做”不算增量改版。按以下顺序：

## 1. 记录请求

```bash
python scripts/wishctl.py change <dir> "把电源指示灯改成 3.3V 仍可见"
```

生成 `changes/CHG-###.md`。逐项填写：

- 新的/被修改/被删除的 R#；
- 是否触碰锁 (Locks) — 若触碰，必须把“需要用户明确同意改锁”写下来，**不能自行改锁**；
- 受影响的原理图/PCB 对象、网络、位号、封装；
- 验收计划：改前怎样、改后怎样。

## 2. 保护原工程，做 diff

1. 记录原工程快照（复制 `hardware/` 到 `evidence/before-<CHG>.eprj3/` 或在 git 中做 commit）。
2. 在**原工程**中改（保持工程 UUID、位号等不变），不要新建一个无关工程。
3. 保存后跑：
   ```bash
   python -m eprj_doctor diff old new --json > evidence/diff-<CHG>.json
   python -m eprj_doctor check <new> --json --out evidence/eprj-doctor-<CHG>.md
   ```
   把 diff 摘要（+ / − / ~ 的元件与导线页变化）写进 CHG 文件。
4. 对照 locks：确认所有锁仍然满足；不满足 → 停下反馈用户。

## 3. 重跑

- 跑与该变更相关的验收（以及 EPRJ Doctor 全量检查）。
- 新增需求 → 在 `spec.md` 里追加 R#，旧需求不要偷偷改文字。
- 改了 `spec.md` 的文字与验收方式 → 在 CHG 中留原因。
- `wishctl verify <dir> --project ...` 更新 `state.json` 的 last_verification。
- 更新 `report.md` 和 `changes/CHG-###.md` 的复验勾选项。

## 4. 交付格式

在 reply 与 report 中列出：

```
改前 → 改后：
- 受影响 R#：R2 → R2'
- 没变：锁 A/B；R1、R3 回归通过
- diff：+1 元件，-0 元件，~1 属性；导线页 0 处变化
- 验证：EPRJ Doctor 0 error（evidence/...）；官方 format.validate ...
- 未验证：实物/TBD
```
