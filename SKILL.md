---
name: wish-hardware
description: >-
  许愿式硬件开发：用户说一句“我想做一个……”或提出硬件需求，把它转成可测需求、方案与选型、
  嘉立创EDA专业版 .eprj3 原理图/PCB/BOM 与制造文件，并做闭环验证和原工程增量改版。
  适用于“许愿式硬件”“一句话做硬件”“帮我设计一块板/一个电路”“把这个想法做成硬件”等请求。
---

# Wish Hardware — 一句话到可验证的硬件

一句话不是终点，而是一份待澄清的愿望。你负责把它变成：**可测的需求 → 有理由的方案 → 可编辑的嘉立创EDA工程 → 能复核的证据**。

这个 skill 是工作合同和检查表，不是猜测器。**没有实测证据的事情，不许写成“已验证”。**

## 硬性原则

1. **先写验收，再做设计。** 每个需求 (R#) 都必须有一句可观察的验收方式；没有验收方式的愿望不算完成。
2. **一句愿望也能开工。** 缺的信息先写成显式假设 (`Assumptions`) 或待确认项；只有涉及人身安全、明显不可逆或有法律/合规风险时才先问用户。
3. **分级做最小可行版本。** 先做最小、能测的一版；功率、市电、电芯充电、锂电池保护等高风险部分没有完整设计能力时，明确标为不做，并建议改用现成认证模块。
4. **真实工具才能产生证据。** 用 `easyeda-cli` skill / `lceda-pro` 操作嘉立创EDA；用 `EPRJ Doctor` 做结构检查；用 `lceda-pro format validate` 做官方文件校验。没有运行就如实说没运行。
5. **锁定约束 (Locks) 不可静默改动。** 任何改版都要先记录变更请求，再对比前后差异、重跑受影响验收。
6. **不要假冒制造。** 没打样/没实测，就只能写“设计完成，待打样验证”；不要写“已通过 DRC/已量产”，除非你真的运行并保存了证据。
7. **对外部事实查来源。** 器件参数、库存、价格以官方数据手册/供应商页面为准并留下链接；查不到就写“待确认”。

## 工作区

在用户允许的路径内建立（建议在当前工作目录的 `wishes/<slug>/`）：

```
wishes/<slug>/
├── wish.md            # 原始一句话 + 用户补充
├── spec.md            # 可测需求、假设、非目标、锁定约束
├── design.md          # 系统框图、选型、电源预算、风险、测试计划
├── BOM.csv            # 位号/用途/料号/封装/数量/关键规格/来源/状态
├── state.json         # 机器状态（wishctl 读写）
├── hardware/<name>.eprj3/
├── exports/           # BOM / Gerber / 钻孔等导出
├── evidence/          # 命令、报告、截图；不许伪造
├── changes/CHG-001.md # 每次变更请求
├── screenshots/
└── report.md          # 最终交付报告（愿望→需求→证据）
```

可用 `scripts/wishctl.py` 建目录、记录需求和锁、记录变更、跑 EPRJ Doctor、检查 gate：

```bash
python <skill-dir>/scripts/wishctl.py new "我想做一个 USB 5V 供电的 555 呼吸灯板" --dir wishes/555-breath
python <skill-dir>/scripts/wishctl.py add-req <dir> --text "5V USB-C 输入，带反接和过流保护" --accept "接 5V 电源，串表读输入电流 < 150 mA；反接时无损坏"
python <skill-dir>/scripts/wishctl.py lock <dir> "输入只用 USB 5V（不做市电）"
python <skill-dir>/scripts/wishctl.py gate <dir>       # 缺需求/验收/锁 → 退出 1
python <skill-dir>/scripts/wishctl.py verify <dir>     # 调 EPRJ Doctor，结果写进 evidence/
python <skill-dir>/scripts/wishctl.py status <dir>
```

`wishctl` 不会替你思考或画图；它只是把状态和证据放在同一个地方。**spec.md / design.md / report.md 的正文由你写。**

## 工作流

详细规则在 `references/`，用到哪一步就读哪一篇。

### 0. 读愿望，开工作区

- 记录用户原话 (wish.md)。提取：用途、输入/输出、供电、尺寸/结构、成本、环境、交互、必须/想要。
- 若用户已经明确说“就按这个做”，不要再问一长串澄清题。列出假设，直接走最小可行版本。
- 建工作区：`wishctl new "<愿望原文>" --dir ...`。`wish.md` 里保留“用户原话”。
- 读 `references/requirement-gate.md`，把愿望拆成 1–5 条可测需求，写进 `spec.md` + `wishctl add-req`。
- 记录不能变的锁：`wishctl lock`。典型锁：供电范围、接口、尺寸、成本上限、不能用的器件、禁止市电等。

### 1. 方案与选型

- 读 `references/design-playbook.md`。写 `design.md`：框图/信号流、电源预算、接口与保护、关键器件选型、成本、风险、测试计划。
- 每一条关键决策写成 D#：选了什么、为什么、否掉了什么、还剩什么风险。
- 更新 `BOM.csv`；未知项明确 `status=待确认`，不要编造库存或价格。
- 如果需要真实器件来源，先查官网/数据手册并记录来源链接。

### 2. 在嘉立创EDA工程里实现

- 读 `references/build-with-easyeda.md`，并加载 `easyeda-cli` skill。
- 先 `lceda-pro --help` / `doctor` / `mode query` 验证本机 CLI；通过 CLI `open` 一个 .eprj3 工程或新建工程；优先使用 Source API，并 await 正确的持久化/一致性 barrier。
- 原理图、PCB、BOM 都必须能从工程里回读；每次修改后跑：
  - `EPRJ Doctor`（自有结构规则）
  - 官方 `format validate`（注意 `value.ok` 可能是 false 而顶层 `ok` 仍为 true）
- 记录实际执行的命令和返回摘要到 `evidence/commands.log`，保存截图到 `screenshots/`。
- 若新建设计超出你当前的可验证能力：停在“需求+方案+待办”，如实说明缺口，不伪造完成。

### 3. 导出、验证、报告

- 读 `references/verification-and-handoff.md`。
- 至少跑：`wishctl verify <dir> --project <eprj3 路径>`；如果本机有 `lceda-pro`，再加 `--official`。
- 退出码 0 且 summary error=0 才可以写“通过静态体检”。官方 validator 若报告 legacy 字段缺失，用 `--official-lenient` 并如实记录两种结果。
- 导出 BOM；只有 CLI 成功导出并验证过文件存在，才能说“有制造文件”。
- 写 `report.md`：**愿望 → R# → 验收条件 → 实际证据（文件/命令/截图）→ 限制/未做**。
- 没做的事写成 "未验证 / 未打样"，不要写成正面结论。

### 4. 用户说“再改一下……”

- 读 `references/incremental-change.md`。
- `wishctl change <dir> "<变更原文>"` → `changes/CHG-XXX.md`。
- 先做影响分析：哪些 R#、Locks、网络受影响？新需求有没有冲突？
- 在原工程上改（不要复制旧工程重新开始）；保存改前副本或用 git/快照，然后跑 `EPRJ Doctor diff before after`。
- 锁不能静默改动；要改锁，必须明确写进变更记录并得到用户口令。
- 重跑受影响验收 + 全部 EPRJ Doctor；更新报告和证据。

## 交付定义 (Definition of Done)

- [ ] `spec.md` 至少 1 条 R#，每条都有可测的验收方式；Assumptions 写清。
- [ ] `design.md` 写明方案、电源预算、选型、风险；关键决策有 D#。
- [ ] `BOM.csv` 无空白或假数据；“待确认”项有清单。
- [ ] 有可编辑的 `.eprj3`（若这一步能做）；`EPRJ Doctor` 报告保存；官方 format.validate 结果如实记录。
- [ ] `evidence/` 有命令日志与原始结果，不是只有一句“通过”。
- [ ] `report.md` 有“愿望→需求→证据→限制”的对应表。
- [ ] 任何未验证/未打样/未导出的项目都明确标注。

## 参考文件（按需读，不要一次全读）

- `references/requirement-gate.md` — 如何从一句话抽需求、验收、假设和锁。
- `references/design-playbook.md` — 方案/电源预算/选型/风险模板。
- `references/build-with-easyeda.md` — 用 easyeda-cli 建/改工程与验证的流程。
- `references/verification-and-handoff.md` — 验证、证据、报告的格式。
- `references/incremental-change.md` — 原工程增量改版。
- `examples/led-indicator-5v/` — 端到端最小验证例：一句愿望 → 4 条 R# → 用 EasyEDA CLI 建可编辑 `.eprj3`（原理图 + PCB）→ 网表回读 + SCH/PCB DRC true + ratlines 0 → EPRJ Doctor 0 findings → 官方 format.validate 0 error / 0 warning → Gerber/pick-and-place/BOM。未打样/未实测。
- `examples/usb-555-breathing-light/` — 概念实例：一句愿望 → 需求/方案/BOM 草案（尚未建 `.eprj3`）。
