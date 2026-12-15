# 用 EasyEDA CLI 建/改 .eprj3 工程

先加载本机 `easyeda-cli` skill，并以其 `SKILL.md` 与当前安装版的 `--help` / `doc` 输出为准；
本文件只是把 Wish Hardware 的流程接到那条命令线上。**命令和 API 签名可能随版本变化，先查，后做。**

## 0. 预检（不要硬编码绝对路径）

```text
lceda-pro --help
lceda-pro doctor
lceda-pro mode query
lceda-pro session list
```

- 安装版是 mainland `lceda-pro`；国际版是 `easyeda-pro`。不要混用。
- `doctor` 的 `connected:false` → 还没有 editor 窗口；可以 `lceda-pro open` 创建 session。
- 记下 `--help` 顶部的版本号（例如 `JLCEDA Pro 4.1.128...`）。

## 1. 打开/新建一个 .eprj3 工程

```text
lceda-pro open --path C:/.../wishes/<slug>/hardware/<name>.eprj3
# 或无项目打开一个空白 editor（再通过 API 创建工程）
lceda-pro open --headless true
```

- `open` 返回 `value.sessionId`；后面的 `invoke` 都用它。
- `.eprj3` 目录项目会双向同步：磁盘修改会自动重新加载，编辑器保存会写到磁盘。
- `session list` 查看 `origin`；`origin:user` 的窗口不要关闭。

## 2. 找 API：永远从本机 doc 开始

```text
lceda-pro doc api --search createProject
lceda-pro doc api --class-name DMT_Project
lceda-pro doc api --class-name DMT_Project --method-name createProject
lceda-pro doc format --search ...
lceda-pro doc format --class-name <T>
```

- 不要运行没有参数的 `doc api` / `doc format`（会 dump 整个 namespace，浪费上下文）。
- 写代码前读清方法的参数、返回、示例；不知道的字段先查 format 定义。
- Source API 类名一般映射为 `eda.dmt_Project`、`eda.sch_SourcePrimitiveComponent` 等（`callPath` 以 doc 为准）。
- 新工程通常“不初始化任何文档”，要显式创建 schematic / pcb / board 等（以本机 doc 为准）。
- 写入后 await 相应 barrier：`SCH_SourceDocument.waitForPersistReady`、`SCH_Document.waitForAllDocsConsistent` 等。
- PCB source 在部分版本是 alpha；不工作就用 canvas `PCB_Primitive*` 路径，或如实记录未完成。

## 3. invoke 的安全用法

```text
lceda-pro invoke --session <id> --code-file tmp/step.js --args '{"key":"value"}' --timeout 120000
```

- `--code-file` 是 async 函数体；用 `return`；大段代码不要塞 `--code`（Windows 命令行 ~32KB）。
- 顶层 `ok:true` 只代表代码跑了，不代表业务成功：检查 `value` / 业务方法的 `ok`，失败就 throw。
- 每次只做一件事：建工程 → 创建原理图 → 加器件/导线 → 保存 → 验证；结果保存到对应 evidence 文件。
- 运行结果里的 JSON/stdout 应写入 `evidence/`（例如 `invoke-create-project.json`），不要只说“成功了”。

## 4. 每次改完：两层校验

1. **官方文件校验**（每个被改的 `.esch2/.epcb2/.epan2`）：

   ```text
   lceda-pro format validate --file <file>
   ```

   注意嵌套结果：顶层 `ok:true` 但 `value.ok:false` 仍表示有 ERROR。查看 `value.summary` / `value.problems`。旧文件可用 `--lenient`，但要在报告写明。

2. **EPRJ Doctor 结构体检**：

   ```text
   python -m eprj_doctor check <project.eprj3> --json --out evidence/eprj-doctor.md
   # 可选联动官方 validate
   python -m eprj_doctor check <project.eprj3> --official --json
   ```

   或 `wishctl verify <dir> --project ... [--official]`，它会把报告保存到 `evidence/` 并更新 `state.json`。

## 5. 导出、截图、收尾

- 先 `doc api --search` 找导出方法（BOM / netlist / Gerber / PNG screenshot）并用正确的 session 调用。
- 确认 `exports/` 里的文件**真的存在且非空**，再在报告里说导出了什么。
- 每次写盘成功后，从磁盘用 `EPRJ Doctor` 或官方 format.validate 再读一次。
- 结束时 `lceda-pro session close --session <id> --destroy`（只关自己创建的 session）。
- `session list` 确认；把关闭结果记进 evidence。

## 6. 这轮做不完怎么办

如果 API 探索失败、版本不支持或 GUI 步骤需要人点：

- 写清“已做到哪一步、命令与错误、下一步需要什么”；
- 保留可恢复的 `state.json`、工程目录和 evidence；
- 不要把未完成的工程写成“完成”；不要用假数据填充工程来凑数。
