#!/usr/bin/env python3
"""Small state machine / evidence recorder for the wish-hardware skill.

It does not pretend to design circuits by itself.  It gives the agent one
place for the wish, the measurable requirements, locked constraints, design
decisions, change requests and validation evidence.

Run ``python scripts/wishctl.py --help`` for commands.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = 1


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    if s:
        return s[:48]
    return "wish-" + time.strftime("%Y%m%d-%H%M%S")


def state_path(root: Path) -> Path:
    return root / "state.json"


def load(root: Path) -> dict[str, Any]:
    p = state_path(root)
    if not p.exists():
        raise SystemExit(f"no state.json in {root}; run 'new' first")
    return json.loads(p.read_text(encoding="utf-8"))


def save(root: Path, state: dict[str, Any]) -> None:
    state["updated_at"] = now()
    state_path(root).write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_new(path: Path, text: str) -> None:
    if not path.exists():
        path.write_text(text, encoding="utf-8", newline="\n")


def spec_template(slug: str, wish: str) -> str:
    return (
        f"# 需求规格 / Spec — {slug}\n\n"
        f"> 原始愿望：{wish}\n\n"
        "## 假设（Assumptions）\n\n"
        "- （尚未补全）\n\n"
        "## 需求（必须可测）\n\n"
        "| 编号 | 需求陈述 | 验收方式（在什么条件下，看到什么） | 优先级 |\n"
        "|---|---|---|---|\n"
        "| R1 | TODO | TODO | must |\n\n"
        "## 非目标（Non-goals）\n\n"
        "- TODO\n\n"
        "## 锁定的约束（Locks）\n\n"
        "- 用 `python scripts/wishctl.py lock <dir> \"...\"` 记录。\n\n"
        "> 规则：未写进验收方式的愿望不算验收通过。\n"
    )


def design_template(slug: str) -> str:
    return (
        f"# 方案与选型 — {slug}\n\n"
        "## 1. 系统框图与信号流\n\n"
        "（电源 → 保护 → 调节 → 负载；输入/输出/控制/指示灯。）\n\n"
        "## 2. 关键决策（Decision log）\n\n"
        "- D1：……（理由；被否方案）\n\n"
        "## 3. 电源预算\n\n"
        "| 负载 | 电压 | 最大电流 | 备注 |\n|---|---:|---:|---|\n\n"
        "## 4. BOM / 选型\n\n"
        "| 位号 | 用途 | 器件/料号 | 封装 | 数量 | 关键规格 | 来源 |\n|---|---|---|---|---:|---|---|\n\n"
        "> 无来源/无库存信息的料号必须标为「待确认」，不得写成已验证。\n\n"
        "## 5. 风险与保护\n\n"
        "- 过流、反接、过热、ESD、未用引脚……\n\n"
        "## 6. 测试/验收计划\n\n"
        "（逐条对应 spec 的 R#。）\n"
    )


def wish_template(wish: str) -> str:
    return (
        f"# 许愿原文\n\n> {wish}\n\n"
        "## 补充信息（由用户追加）\n\n"
        "- （无）\n\n"
        "## 工作规则\n\n"
        "- 用户只说一句也可以开工：缺的细节写成显式假设，不要用提问卡住。\n"
        "- 只有会影响人身安全或明显不可逆的问题才先问。\n"
    )


def cmd_new(args: argparse.Namespace) -> int:
    if args.dir:
        root = Path(args.dir).expanduser().resolve()
    else:
        root = (Path.cwd() / "wishes" / (args.slug or slugify(args.wish))).resolve()
    if state_path(root).exists() and not args.force:
        print(f"already exists: {root} (use --force to attempt adding missing templates only)")
        return 1
    for d in ("evidence", "changes", "hardware", "exports", "screenshots"):
        (root / d).mkdir(parents=True, exist_ok=True)
    slug = args.slug or root.name
    state: dict[str, Any] = {
        "schema_version": SCHEMA,
        "slug": slug,
        "wish": args.wish,
        "created_at": now(),
        "updated_at": now(),
        "stage": "intake",
        "requirements": [],
        "locks": [],
        "decisions": [],
        "changes": [],
        "last_verification": None,
    }
    write_new(state_path(root), json.dumps(state, ensure_ascii=False, indent=2) + "\n")
    write_new(root / "wish.md", wish_template(args.wish))
    write_new(root / "spec.md", spec_template(slug, args.wish))
    write_new(root / "design.md", design_template(slug))
    write_new(root / "BOM.csv", "ref,use,part,package,qty,key_spec,source,status\n")
    write_new(root / "report.md", "# 交付报告\n\n（完成后由 agent 写：愿望→需求→证据→限制。）\n")
    write_new(root / "evidence" / "commands.log", "# one command per line is appended by wishctl verify\n")
    print(f"created {root}")
    print("next: fill spec.md (one or more measurable requirements), then record locks with 'lock'")
    print("      add requirements: python scripts/wishctl.py add-req <dir> --text '...' --accept '...'")
    return 0


def next_requirement_id(state: dict[str, Any]) -> str:
    nums = [int(r["id"][1:]) for r in state["requirements"] if r.get("id", "").startswith("R") and r["id"][1:].isdigit()]
    return "R" + str(max(nums, default=0) + 1)


def cmd_add_req(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    s = load(root)
    rid = args.id or next_requirement_id(s)
    if any(r.get("id") == rid for r in s["requirements"]):
        raise SystemExit(f"duplicate requirement id: {rid}")
    s["requirements"].append({"id": rid, "statement": args.text, "acceptance": args.accept or "", "priority": args.priority})
    save(root, s)
    print(f"added {rid}: {args.text}")
    return 0


def cmd_lock(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    s = load(root)
    if args.text not in s["locks"]:
        s["locks"].append(args.text)
    save(root, s)
    print(f"locked: {args.text}")
    return 0


def cmd_decide(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    s = load(root)
    n = len(s["decisions"]) + 1
    did = args.id or f"D{n}"
    s["decisions"].append({"id": did, "text": args.text, "at": now()})
    save(root, s)
    print(f"decided {did}: {args.text}")
    return 0


def cmd_change(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    s = load(root)
    n = len(s["changes"]) + 1
    cid = f"CHG-{n:03d}"
    s["changes"].append({"id": cid, "request": args.request, "status": "open", "created_at": now()})
    save(root, s)
    text = (
        f"# {cid} — 变更请求\n\n> {args.request}\n\n"
        "## 影响分析\n\n- 受影响需求：\n- 受影响锁：\n- 受影响原理图网络：\n\n"
        "## 改前 / 改后（EPRJ Doctor diff）\n\n（粘贴 `python -m eprj_doctor diff old new` 的关键结果）\n\n"
        "## 复验\n\n- [ ] 所有锁仍满足\n- [ ] 受影响验收重跑\n- [ ] EPRJ Doctor 无 error\n"
    )
    write_new(root / "changes" / f"{cid}.md", text)
    print(f"recorded {cid}: {args.request}")
    return 0


def cmd_gate(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    s = load(root)
    errors = []
    if not s["requirements"]:
        errors.append("no requirements yet")
    for r in s["requirements"]:
        if not str(r.get("acceptance", "")).strip():
            errors.append(f"{r['id']} lacks an acceptance test")
        if "TODO" in r.get("acceptance", "") or "TODO" in r.get("statement", ""):
            errors.append(f"{r['id']} still contains TODO")
    if not s["locks"]:
        errors.append("no locked constraints yet")
    if errors:
        print("GATE: FAIL")
        for e in errors:
            print(" -", e)
        return 1
    print(f"GATE: PASS ({len(s['requirements'])} requirements, {len(s['locks'])} locks)")
    return 0


def _find_doctor() -> list[str] | None:
    # Preferred: the python running this script can import eprj_doctor.
    try:
        __import__("eprj_doctor")
        return [sys.executable, "-m", "eprj_doctor"]
    except Exception:
        pass
    env = os.environ.get("EPRJ_DOCTOR_HOME")
    if env:
        p = Path(env).resolve()
        if (p / "eprj_doctor").exists():
            return [sys.executable, "-m", "eprj_doctor"]
    return None


def cmd_verify(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    s = load(root)
    if args.doctor_home:
        os.environ["EPRJ_DOCTOR_HOME"] = str(Path(args.doctor_home).resolve())
    project = args.project
    if not project:
        # find exactly one .eprj3 directory under hardware/
        cands = [p for p in (root / "hardware").glob("*.eprj3") if p.is_dir()]
        if len(cands) == 1:
            project = str(cands[0])
    if not project:
        print("verify: no --project given and hardware/ does not contain exactly one .eprj3 folder")
        return 2
    cmd = _find_doctor()
    if not cmd:
        print("verify: cannot import eprj_doctor. Put the EPRJ Doctor repo on PYTHONPATH, set EPRJ_DOCTOR_HOME, or pip install it.")
        return 2
    argv = cmd + ["check", project, "--json", "--out", str(root / "evidence" / "eprj-doctor.md")]
    if args.official:
        argv.append("--official")
        if args.official_lenient:
            argv.append("--official-lenient")
    env = os.environ.copy()
    if args.doctor_home:
        env["PYTHONPATH"] = str(Path(args.doctor_home).resolve()) + os.pathsep + env.get("PYTHONPATH", "")
    proc = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    try:
        report = json.loads(proc.stdout)
    except Exception:
        print(proc.stdout[-2000:])
        print(proc.stderr[-2000:], file=sys.stderr)
        return proc.returncode or 2
    (root / "evidence" / "eprj-doctor.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with open(root / "evidence" / "commands.log", "a", encoding="utf-8") as fh:
        fh.write(f"{now()}\t{' '.join(argv)}\n")
    summary = report.get("summary", {})
    off_obj = report.get("official_validation")
    off = off_obj.get("summary", {}) if isinstance(off_obj, dict) else {}
    s["last_verification"] = {
        "at": now(),
        "project": str(project),
        "error": summary.get("error", 0),
        "warning": summary.get("warning", 0),
        "official_checked": bool(off_obj),
        "official_error": off.get("error") if off_obj else None,
        "official_warning": off.get("warning") if off_obj else None,
        "report": "evidence/eprj-doctor.json",
    }
    if summary.get("error", 0) == 0 and not off.get("error", 0):
        s["stage"] = "verify-passed"
    else:
        s["stage"] = "verify-failed"
    save(root, s)
    print(f"EPRJ Doctor: {summary.get('error', 0)} error / {summary.get('warning', 0)} warning"
          + (f" · official: {off.get('error', 0)} error / {off.get('warning', 0)} warning" if off else ""))
    print("report: evidence/eprj-doctor.json")
    return 0 if (summary.get("error", 0) == 0 and not off.get("error", 0)) else 1


def cmd_status(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    s = load(root)
    print(f"wish: {s['wish']}")
    print(f"dir: {root}")
    print(f"stage: {s.get('stage')}")
    print(f"requirements: {len(s['requirements'])}  locks: {len(s['locks'])}  changes: {len(s['changes'])}")
    for r in s["requirements"]:
        print(f"  {r['id']}: {r['statement']}  [accept: {r.get('acceptance','') or 'MISSING'}]")
    if s.get("last_verification"):
        print("last verification:", json.dumps(s["last_verification"], ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="wishctl", description="wish-hardware skill state and evidence helper")
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("wish")
    n.add_argument("--dir")
    n.add_argument("--slug")
    n.add_argument("--force", action="store_true")
    n.set_defaults(func=cmd_new)
    a = sub.add_parser("add-req")
    a.add_argument("dir")
    a.add_argument("--text", required=True)
    a.add_argument("--accept", default="")
    a.add_argument("--id")
    a.add_argument("--priority", default="must")
    a.set_defaults(func=cmd_add_req)
    l = sub.add_parser("lock")
    l.add_argument("dir")
    l.add_argument("text")
    l.set_defaults(func=cmd_lock)
    d = sub.add_parser("decide")
    d.add_argument("dir")
    d.add_argument("text")
    d.add_argument("--id")
    d.set_defaults(func=cmd_decide)
    c = sub.add_parser("change")
    c.add_argument("dir")
    c.add_argument("request")
    c.set_defaults(func=cmd_change)
    g = sub.add_parser("gate")
    g.add_argument("dir")
    g.set_defaults(func=cmd_gate)
    v = sub.add_parser("verify")
    v.add_argument("dir")
    v.add_argument("--project")
    v.add_argument("--official", action="store_true")
    v.add_argument("--official-lenient", action="store_true")
    v.add_argument("--doctor-home", help="directory containing the eprj_doctor package")
    v.set_defaults(func=cmd_verify)
    st = sub.add_parser("status")
    st.add_argument("dir")
    st.set_defaults(func=cmd_status)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
