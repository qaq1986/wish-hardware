#!/usr/bin/env python3
"""Rebuild the led-indicator-5v local .eprj3 from its exported full source.

Our session was created in ONLINE mode, so EasyEDA does not write a local eprj3
directly.  We exported the full project source (epru) plus the page source and
rebuilt a folder-format project with a manifest for the records we chose.  The
result was then reopened with `lceda-pro open --path` and its netlist/Drc were
checked by the example's report.

This tool makes the reconstruction repeatable.  It is not part of the generic
wishctl state machine.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "examples" / "led-indicator-5v"
BOARD = "422adc2052c3ed79"
SCH = "29ad298743ff4248"
PAGE = "c2d369e06cddaaed"
PCB = "b2a19fd3439afb75"
TEAM = "d07ec2444a104c4f9f3081a499fc31b2"
NAME = "led-indicator-5v"


def groups(src: str):
    blocks = []
    cur = None
    for line in src.splitlines():
        if line.startswith('{"type":"DOCHEAD"'):
            if cur is not None:
                blocks.append(cur)
            cur = [line]
        elif cur is not None:
            cur.append(line)
    if cur is not None:
        blocks.append(cur)
    out = {}
    for b in blocks:
        meta = json.loads(b[0].split("||", 1)[1].rstrip("|"))
        out.setdefault(meta.get("docType"), []).append((meta.get("uuid"), b))
    return out


def build(epru: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "sch" / "Schematic1").mkdir(parents=True, exist_ok=True)
    (out / "pcb").mkdir(parents=True, exist_ok=True)
    g = groups(epru.read_text(encoding="utf-8"))
    # A .esch2 is self-contained: referenced LIB docs come before the page.
    merged = []
    for t in ("SYMBOL", "FOOTPRINT", "DEVICE", "BLOB"):
        for _, b in g.get(t, []):
            merged += b
    merged += g["SCH_PAGE"][0][1]  # exactly one page in this example
    (out / "sch" / "Schematic1" / "P1.esch2").write_text("\n".join(merged) + "\n", encoding="utf-8", newline="\n")
    (out / "sch" / "Schematic1" / "Schematic1.ecfg").write_text("\n".join(g["SCH"][0][1]) + "\n", encoding="utf-8", newline="\n")
    (out / "pcb" / "PCB1.epcb2").write_text("\n".join(g["PCB"][0][1]) + "\n", encoding="utf-8", newline="\n")
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    ms = int(time.time() * 1000)
    man = {
        "name": NAME,
        "owner_uuid": TEAM, "creator_uuid": TEAM, "created_at": now, "updated_at": now,
        "modifier_uuid": TEAM, "content": "", "archive": False, "cbb_project": 0,
        "thumb": "", "ticket": 1, "g_ticket": 1, "boards": [], "block_symbol_attrs_groups": {},
        "default_sheet": "", "branch_uuid": "", "pcb_count": 1, "format": "folder",
        "profile": {
            "boards": {BOARD: {"uuid": BOARD, "title": "WishBoard", "zIndex": 1}},
            "schematics": {SCH: {"uuid": SCH, "name": "Schematic1", "board": BOARD, "source": "", "version": str(ms), "updateTime": ms}},
            "sheets": {PAGE: {"uuid": PAGE, "title": "P1", "schematic_uuid": SCH, "zIndex": 1, "source": "", "version": str(ms), "updateTime": ms}},
            "pcbs": {PCB: {"uuid": PCB, "title": "PCB1", "board": BOARD, "parent_uuid": "", "source": "", "version": str(ms), "updateTime": ms}},
            "panels": {}, "blockSymbols": {}, "owner": {"uuid": TEAM}, "simSchematics": {}, "simulations": {},
        },
        "config": {"defaultSheet": "", "settings": {}},
    }
    (out / f"{NAME}.eprj3").write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("rebuilt", out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--epru", default=str(EX / "evidence" / "wish-project-full.epru"))
    ap.add_argument("--out", default=str(EX / "hardware" / "led-indicator-5v.eprj3"))
    a = ap.parse_args()
    build(Path(a.epru), Path(a.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
