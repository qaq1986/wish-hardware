#!/usr/bin/env python3
"""Build a short, reproducible demo video for Wish Hardware v0.3.

Everything shown is based on the real example under examples/led-indicator-5v:
the schematic screenshot, the EPRJ Doctor summary, and the official format.validate
summary recorded in its report.md.  No external service is called.

Requires Pillow and a modern ffmpeg (imageio-ffmpeg is used if available).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "examples" / "led-indicator-5v"
OUT = ROOT / "docs"
W, H = 1280, 720
BG = "#0b1425"
CARD = "#142238"
LINE = "#2c4360"
FG = "#e6f0fb"
MUTED = "#92a6bd"
CYAN = "#4dd8f0"
GREEN = "#5ee7a0"
AMBER = "#f3c96b"


def fnt(size: int, bold: bool = False):
    for name in (("msyhbd.ttc", "msyh.ttc") if bold else ("msyh.ttc",)):
        p = Path("C:/Windows/Fonts") / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def wrap(draw, text, font, width, max_lines=6):
    lines = []
    cur = ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if draw.textlength(cur + ch, font=font) > width and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def bg():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 8), fill=CYAN)
    d.text((60, 28), "WISH HARDWARE  ·  v0.3", font=fnt(20, True), fill=CYAN)
    return img, d


def footer(d, text="wish-hardware · github.com/qaq1986/wish-hardware"):
    d.text((60, H - 44), text, font=fnt(18), fill=MUTED)


def title(d, text, y=94, size=52):
    d.text((60, y), text, font=fnt(size, True), fill=FG)


def slide1():
    img, d = bg()
    d.text((60, 170), "Wish Hardware", font=fnt(116, True), fill=FG)
    d.text((64, 322), "许愿式硬件开发 Agent Skill", font=fnt(46, True), fill=CYAN)
    d.text((64, 410), "一句话  →  可测需求  →  方案/选型  →  .eprj3  →  证据", font=fnt(32), fill=FG)
    d.line((64, 500, 1200, 500), fill=LINE, width=2)
    d.text((64, 532), "v0.3 端到端最小验证例  ·  led-indicator-5v", font=fnt(30), fill=MUTED)
    footer(d)
    return img, 2.8


def slide2():
    img, d = bg()
    title(d, "① 一句愿望")
    d.rounded_rectangle((60, 170, 1220, 390), radius=22, fill=CARD, outline=LINE, width=2)
    d.text((92, 200), "用户原话  /  wish.md", font=fnt(23), fill=CYAN)
    quote = "「我想做一个 5V 供电的红色 LED 指示灯模块：2P 2.54mm 排针输入，1kΩ 限流电阻，0603 红色 LED。」"
    y = 254
    for line in wrap(d, quote, fnt(36), 1090, 2):
        d.text((92, y), line, font=fnt(36), fill=FG)
        y += 58
    d.text((64, 440), "不靠追问一堆问题：缺的信息写成显式假设 + Locks", font=fnt(32), fill=AMBER)
    d.text((64, 500), "假设：pin1=5V / pin2=GND · 无 MCU · 无防反接 · 2 层 PCB 最小验证", font=fnt(25), fill=MUTED)
    footer(d)
    return img, 4.0


def slide3():
    img, d = bg()
    title(d, "② 先写验收，再做设计")
    rows = [
        ("R1", "J1 2P 2.54mm 输入：pin1=5V，pin2=GND"),
        ("R2", "5V → R1 1kΩ → LED1 阳极 → 阴极 GND"),
        ("R3", "5V 点亮红色 0603 LED，约 2.6–3.2mA"),
        ("R4", "PCB 完成：板框 1040×480mil · 5 段走线 · DRC=true"),
    ]
    y = 170
    for rid, txt in rows:
        d.rounded_rectangle((60, y, 1220, y + 84), radius=14, fill=CARD, outline=LINE, width=1)
        d.text((86, y + 17), rid, font=fnt(34, True), fill=CYAN)
        d.text((178, y + 21), txt, font=fnt(27), fill=FG)
        y += 94
    d.text((64, 548), "验收：网表回读 + SCH_Drc / PCB_Drc strict=true → true；ratlines=0", font=fnt(24), fill=GREEN)
    d.text((64, 590), "R3 的实测项『5V 点亮 / 2–4mA』尚未验证 —— 只写「未测」", font=fnt(24), fill=AMBER)
    d.text((64, 632), "Locks：5V only · 2P 2.54 · 1kΩ 0603 · 红 LED 0603 · 无 MCU", font=fnt(22), fill=MUTED)
    footer(d)
    return img, 5.0


def slide4():
    img, d = bg()
    title(d, "③ EasyEDA CLI：原理图 → PCB（Source API）", y=68, size=44)
    # schematic crop: real screenshot from the example
    sp = EX / "screenshots" / "schematic-circuit.png"
    if sp.exists():
        s = Image.open(sp).convert("RGB")
        s = s.resize((760, 427))
        img.paste(s, (60, 145))
    d.rounded_rectangle((860, 150, 1220, 470), radius=16, fill=CARD, outline=LINE, width=2)
    lines = [
        ("3 器件：R1 · LED1 · J1", FG),
        ("3 网络：VIN_5V · LED_A · GND", FG),
        ("", FG),
        ("PCB：1040×480 mil", CYAN),
        ("5 段走线（20 mil）", FG),
        ("PCB DRC=true · ratlines=0", GREEN),
    ]
    yy = 170
    for text, color in lines:
        d.text((884, yy), text, font=fnt(24, text.startswith("PCB")), fill=color)
        yy += 46 if text else 18
    d.text((64, 582), "原理图：Component.add×3 · Wire.add×3  →  PCB: importChanges · Line×5 · Polyline×1", font=fnt(21), fill=MUTED)
    d.text((64, 622), "open --path 重新打开 → 网表回读 → SCH/PCB DRC true → ratlines 0", font=fnt(24), fill=GREEN)
    footer(d)
    return img, 7.0


def slide5():
    img, d = bg()
    title(d, "④ 两层验证：真实工具，真实结果")
    cards = [
        (60, "EPRJ Doctor", "0 error / 0 warning", GREEN, "10 条结构规则 · findings=[]"),
        (455, "官方 format.validate", "0 error / 0 warning", GREEN, "strict · value.ok:true · 2 info"),
        (850, "EasyEDA 回读", "DRC true · ratlines 0", CYAN, "3 器件 · 3 网络，和写入时一致"),
    ]
    for x, h1, h2, color, note in cards:
        d.rounded_rectangle((x, 180, x + 370, 430), radius=16, fill=CARD, outline=LINE, width=2)
        d.text((x + 22, 202), h1, font=fnt(26, True), fill=FG)
        d.text((x + 22, 262), h2, font=fnt(28, True), fill=color)
        d.text((x + 22, 330), note, font=fnt(20), fill=MUTED)
    d.text((64, 486), "已从磁盘重新打开 .eprj3 → 回读同一份网表 → 官方校验通过 → 写入 evidence/", font=fnt(27), fill=FG)
    d.text((64, 548), "静态检查通过 ≠ 实物通过", font=fnt(38, True), fill=AMBER)
    footer(d)
    return img, 5.5


def slide6():
    img, d = bg()
    title(d, "诚实边界 — 这些还没做")
    items = [
        "未打样、未实测亮度/电流（R3 仍然标『未验证』）",
        "未做 3D、外壳、热/EMC、反接 / ESD / 过压保护",
        "PCB 只有顶层走线，测试点覆盖 0%",
        "官方校验 0 error / 0 warning；2 info 是跨文档引用提示",
    ]
    y = 190
    for it in items:
        d.text((78, y), "×", font=fnt(40, True), fill=AMBER)
        d.text((128, y + 2), it, font=fnt(29), fill=FG)
        y += 82
    d.rounded_rectangle((60, 540, 1220, 650), radius=14, fill="#231f14", outline="#6a5a25", width=2)
    d.text((84, 563), "已完成：原理图+PCB+走线+Gerber/贴片文件  ·  下一步：打样 → 5V 实测", font=fnt(24), fill=AMBER)
    footer(d)
    return img, 4.5


def slide7():
    img, d = bg()
    d.text((60, 180), "现在，说出你的愿望。", font=fnt(68, True), fill=FG)
    d.rounded_rectangle((60, 300, 1220, 460), radius=22, fill=CARD, outline=CYAN, width=3)
    d.text((94, 334), "许愿：我想做一个……", font=fnt(54, True), fill=CYAN)
    d.text((96, 424), "wish-hardware · github.com/qaq1986/wish-hardware", font=fnt(25), fill=MUTED)
    d.text((64, 520), "先写验收，再做设计；没有证据，不许写“已验证”。", font=fnt(30), fill=FG)
    footer(d)
    return img, 3.6


def main():
    OUT.mkdir(exist_ok=True)
    slides = [slide1(), slide2(), slide3(), slide4(), slide5(), slide6(), slide7()]
    tmp = Path(tempfile.mkdtemp(prefix="wish-hardware-video-"))
    from PIL import Image as _Image  # Pillow is already imported
    concat = []
    for i, (img, dur) in enumerate(slides, 1):
        p = tmp / f"slide{i:02d}.png"
        img.save(p, optimize=True)
        concat.append(f"file '{p.as_posix()}'\nduration {dur}\n")
    (tmp / "concat.txt").write_text("".join(concat), encoding="utf-8")
    try:
        sys.path.insert(0, r"C:\Users\pc\Desktop\文档\output\earning\pytools")
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found")
    video = OUT / "demo.mp4"
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
           "-i", str(tmp / "concat.txt"), "-vf", "fps=30,format=yuv420p", "-c:v", "libx264",
           "-crf", "20", "-preset", "medium", "-movflags", "+faststart", str(video)]
    print("running ffmpeg ...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        raise SystemExit(r.returncode)
    slides[0][0].save(OUT / "demo-cover.png", optimize=True)
    print("wrote", video, video.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
