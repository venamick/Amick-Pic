# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Amick Pic contributors
# -*- coding: utf-8 -*-
"""Generate a UI wireframe PNG and SVG for the Amick Pic review package."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

W, H = 1600, 1000
BG = "#EEF1F5"
WIN = "#FFFFFF"
BORDER = "#D9DFE7"
TEXT = "#1F2328"
SUB = "#5B6573"
MUTED = "#8A94A3"
ACCENT = "#2F6FED"
ACCENT_SOFT = "#E8F0FF"
GREEN = "#1A7F37"
QUEUE_BG = "#FBFCFE"

FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"

def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def rr(box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def line(x1, y1, x2, y2, fill=BORDER, width=1):
    d.line((x1, y1, x2, y2), fill=fill, width=width)

def txt(x, y, s, size=13, color=TEXT, bold=False, anchor="la"):
    d.text((x, y), s, font=f(size, bold), fill=color, anchor=anchor)

def pill(box, text, fill, color=TEXT, size=12):
    rr(box, 9, fill)
    txt((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, text, size, color, anchor="mm")

# Window shell
rr((24, 24, 1576, 976), 14, WIN, BORDER)
# Title bar
rr((24, 24, 1576, 76), 14, "#F7F9FC")
d.rectangle((24, 60, 1576, 76), fill="#F7F9FC")
line(24, 76, 1576, 76)
for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
    d.ellipse((44 + i * 22, 42, 58 + i * 22, 56), fill=c)
txt(132, 39, "Amick Pic", 14, TEXT, True)
txt(230, 40, "—  photo_2026_12.jpg", 13, SUB)
# window controls
for x in (1500, 1528):
    line(x - 6, 46, x + 6, 46, "#AAB3BF", 1)
line(1550, 38, 1562, 54, "#AAB3BF", 1)
line(1562, 38, 1550, 54, "#AAB3BF", 1)

# Menu bar
line(24, 108, 1576, 108)
for x, s in [(48, "文件"), (104, "编辑"), (160, "视图"), (216, "转换"), (272, "帮助")]:
    txt(x, 84, s, 13, TEXT)

# Toolbar
rr((24, 108, 1576, 160), 0, "#FFFFFF")
line(24, 160, 1576, 160)
# primary open button
rr((44, 120, 132, 150), 6, ACCENT)
txt(64, 128, "打开", 13, "#FFFFFF", True)
# simple folder icon
d.rounded_rectangle((52, 128, 60, 142), 2, fill="#FFFFFF")
d.line((52, 131, 60, 131), fill=ACCENT, width=1)
# other toolbar buttons
def tool(x, label, w=92):
    rr((x, 120, x + w, 150), 6, "#F2F5F9")
    txt(x + 12, 128, label, 13, TEXT)

tool(144, "保存副本", 96)
tool(252, "批量转换", 96)
line(364, 124, 364, 146, "#DCE2EA")
# nav
for x, sym in [(378, "‹"), (418, "›")]:
    rr((x, 120, x + 32, 150), 6, "#F2F5F9")
    txt(x + 16, 126, sym, 18, TEXT, anchor="mm")
line(466, 124, 466, 146, "#DCE2EA")
# zoom
for x, label in [(480, "−"), (560, "+")]:
    rr((x, 120, x + 32, 150), 6, "#F2F5F9")
    txt(x + 16, 127, label, 16, TEXT, anchor="mm")
rr((518, 120, 554, 150), 6, "#FFFFFF", BORDER)
txt(536, 135, "100%", 12, TEXT, anchor="mm")
# view buttons
tool(612, "适应", 64)
tool(682, "1:1", 54)
tool(742, "旋转", 64)
tool(812, "全屏", 64)
# right toggles
rr((1380, 120, 1452, 150), 6, "#F2F5F9")
txt(1396, 128, "检查器", 13, TEXT)
rr((1462, 120, 1546, 150), 6, "#F2F5F9")
txt(1480, 128, "队列", 13, TEXT)

# Content background
d.rectangle((24, 160, 1576, 820), fill="#FFFFFF")

# Left sidebar
d.rectangle((24, 160, 324, 820), fill="#FAFBFD")
line(324, 160, 324, 820)
txt(44, 178, "文件夹", 12, MUTED, True)
# tree
tree = [("图片", 0, False), ("2026", 1, False), ("旅行", 2, True), ("导出", 2, False),
        ("工作", 1, False), ("下载", 0, False)]
y = 206
for name, depth, active in tree:
    if active:
        rr((36, y - 5, 312, y + 21), 6, ACCENT_SOFT)
        d.rectangle((36, y - 5, 39, y + 21), fill=ACCENT)
    x = 44 + depth * 18
    if depth == 0:
        d.rectangle((x, y + 1, x + 12, y + 11), outline=MUTED, width=1)
    txt(x + 18, y - 2, name, 13, TEXT if active else SUB, active)
    y += 28

line(36, 374, 312, 374)
txt(44, 390, "文件", 12, MUTED, True)
txt(80, 390, "12", 12, MUTED)
# file rows
files = [
    ("photo_2026_12.jpg", "JPEG · 4000×3000", True),
    ("photo_2026_11.jpg", "JPEG · 4000×3000", False),
    ("cover.webp", "WebP · 2400×1600", False),
    ("logo.png", "PNG · 1024×1024", False),
    ("scan_001.tif", "TIFF · 3000×2000", False),
    ("logo.svg", "SVG · 矢量 · 512×512", False),
]
y = 418
for i, (name, meta, active) in enumerate(files):
    if active:
        rr((36, y - 6, 312, y + 48), 7, ACCENT_SOFT)
        d.rectangle((36, y - 6, 39, y + 48), fill=ACCENT)
    # thumb
    rr((48, y, 86, y + 38), 5, "#DDE5F2" if i % 2 == 0 else "#E8E3D8")
    d.polygon([(54, y + 32), (66, y + 12), (78, y + 32)], fill="#9FB3D1")
    d.ellipse((72, y + 7, 80, y + 15), fill="#F2C94C")
    txt(98, y + 2, name, 12, TEXT, active)
    txt(98, y + 21, meta, 10.5, MUTED)
    if name.endswith(".svg"):
        rr((276, y + 3, 304, y + 19), 7, "#E8F0FF")
        txt(290, y + 6, "矢量", 9, ACCENT, True, anchor="ma")
    y += 60

# Viewer
d.rectangle((324, 160, 1236, 820), fill="#1B1D21")
# image frame
ix0, iy0, ix1, iy1 = 370, 200, 1190, 760
# landscape image on separate canvas for clipping
iw, ih = ix1 - ix0, iy1 - iy0
scene = Image.new("RGB", (iw, ih), "#0E1724")
sd = ImageDraw.Draw(scene)
# sky gradient
for yy in range(ih):
    t = yy / ih
    r = int(28 + 90 * t)
    g = int(52 + 70 * t)
    b = int(86 + 40 * t)
    sd.line((0, yy, iw, yy), fill=(r, g, b))
# sun
sd.ellipse((iw * 0.68, ih * 0.16, iw * 0.82, ih * 0.36), fill="#F6C177")
# distant mountains
sd.polygon([(0, ih * 0.62), (iw * 0.18, ih * 0.38), (iw * 0.34, ih * 0.62)], fill="#3C5674")
sd.polygon([(iw * 0.22, ih * 0.64), (iw * 0.48, ih * 0.28), (iw * 0.72, ih * 0.64)], fill="#2C4058")
sd.polygon([(iw * 0.58, ih * 0.66), (iw * 0.78, ih * 0.42), (iw * 1.0, ih * 0.66)], fill="#24384E")
# snow caps
sd.polygon([(iw * 0.42, ih * 0.36), (iw * 0.48, ih * 0.28), (iw * 0.54, ih * 0.36), (iw * 0.48, ih * 0.33)], fill="#DCE7F2")
sd.polygon([(iw * 0.73, ih * 0.48), (iw * 0.78, ih * 0.42), (iw * 0.83, ih * 0.48), (iw * 0.78, ih * 0.46)], fill="#DCE7F2")
# lake
sd.rectangle((0, ih * 0.66, iw, ih), fill="#1D3349")
for yy in range(int(ih * 0.66), ih, 6):
    alpha = 90 - int((yy - ih * 0.66) / ih * 60)
    sd.line((0, yy, iw, yy), fill=(60 + alpha // 4, 95 + alpha // 3, 125 + alpha // 4), width=1)
# reflection of sun
sd.ellipse((iw * 0.71, ih * 0.68, iw * 0.79, ih * 0.75), fill="#C99758")
# foreground
sd.polygon([(0, ih * 0.84), (iw * 0.2, ih * 0.74), (iw * 0.4, ih * 0.86), (0, ih)], fill="#16293A")
sd.polygon([(iw, ih * 0.8), (iw * 0.78, ih * 0.72), (iw * 0.58, ih * 0.86), (iw, ih)], fill="#132433")
# paste with rounded mask
mask = Image.new("L", (iw, ih), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, iw, ih), radius=10, fill=255)
img.paste(scene, (ix0, iy0), mask)
d.rounded_rectangle((ix0, iy0, ix1, iy1), radius=10, outline="#0B0D10", width=1)
# image overlay top left
rr((ix0 + 16, iy0 + 16, ix0 + 334, iy0 + 46), 6, "#000000")
txt(ix0 + 28, iy0 + 24, "photo_2026_12.jpg  ·  4000 × 3000", 12, "#FFFFFF")
# zoom pill bottom right
rr((ix1 - 112, iy1 - 44, ix1 - 16, iy1 - 14), 8, "#000000")
txt(ix1 - 64, iy1 - 29, "100%", 12, "#FFFFFF", anchor="mm")
# loading hint
rr((ix0 + 16, iy1 - 44, ix0 + 250, iy1 - 14), 8, "#000000")
txt(ix0 + 28, iy1 - 36, "预览 · 全分辨率已加载", 11, "#D7DEE8")

# Right inspector
d.rectangle((1236, 160, 1576, 820), fill="#FFFFFF")
line(1236, 160, 1236, 820)
# tabs
tabs = [("信息", 1256, 1300, False), ("转换", 1312, 1356, True), ("预设", 1368, 1412, False)]
for name, x0, x1, active in tabs:
    if active:
        txt((x0 + x1) / 2, 181, name, 13, ACCENT, True, anchor="ma")
        d.rectangle((x0, 198, x1, 201), fill=ACCENT)
    else:
        txt((x0 + x1) / 2, 181, name, 13, SUB, False, anchor="ma")
line(1236, 201, 1576, 201)

x = 1256
w = 300
txt(x, 220, "输出设置", 15, TEXT, True)

def label(y, s):
    txt(x, y, s, 11.5, SUB, True)

def field(y, value, suffix="", h=32):
    rr((x, y, x + w, y + h), 6, "#F7F9FC", BORDER)
    txt(x + 10, y + h / 2, value, 12.5, TEXT, anchor="lm")
    if suffix:
        txt(x + w - 14, y + h / 2, suffix, 11, MUTED, anchor="rm")
    else:
        # chevron
        d.line((x + w - 18, y + 13, x + w - 14, y + 17), fill=MUTED, width=1)
        d.line((x + w - 14, y + 17, x + w - 10, y + 13), fill=MUTED, width=1)

label(250, "输出格式")
field(268, "WebP", "有损")
label(314, "质量")
# slider
line(x, 340, x + w - 52, 340, "#DCE2EA", 4)
line(x, 340, x + 196, 340, ACCENT, 4)
d.ellipse((x + 190, 334, x + 202, 346), fill=ACCENT)
txt(x + w - 8, 340, "82", 13, TEXT, True, anchor="rm")
txt(x, 352, "体积更小", 10, MUTED)
txt(x + w - 8, 352, "质量更高", 10, MUTED, anchor="rm")

label(382, "尺寸")
rr((x, 400, x + 108, 432), 6, "#F7F9FC", BORDER)
txt(x + 10, 416, "长边", 12.5, TEXT, anchor="lm")
rr((x + 116, 400, x + w, 432), 6, "#F7F9FC", BORDER)
txt(x + 126, 416, "1920", 12.5, TEXT, anchor="lm")
txt(x + w - 12, 416, "px", 11.5, MUTED, anchor="rm")

label(448, "元数据")
field(466, "保留安全子集", "GPS")

label(500, "输出到")
rr((x, 518, x + 236, 550), 6, "#F7F9FC", BORDER)
txt(x + 10, 534, "~/Pictures/导出", 12, TEXT, anchor="lm")
rr((x + 244, 518, x + w, 550), 6, "#F2F5F9")
txt(x + 272, 534, "选择", 12, TEXT, anchor="mm")

label(558, "文件名")
field(576, "{name}_{width}", "")

# estimate
rr((x, 620, x + w, 660), 6, "#F0F8F3")
txt(x + 12, 632, "预计", 11, GREEN, True)
txt(x + 52, 631, "约 180 KB  ·  1920 × 1440", 12, GREEN)

# primary button
rr((x, 684, x + w, 724), 7, ACCENT)
txt(x + w / 2, 704, "转换为 WebP", 14, "#FFFFFF", True, anchor="mm")

# secondary hint
txt(x, 740, "Ctrl+Enter 开始  ·  转换后可打开所在文件夹", 10.5, MUTED)
line(1236, 770, 1576, 770)
txt(x, 784, "预设：Web 用 WebP", 11.5, SUB)
rr((x + 196, 774, x + w, 798), 6, "#F2F5F9")
txt(x + 248, 786, "管理", 11, TEXT, anchor="mm")

# Queue
d.rectangle((24, 820, 1576, 948), fill=QUEUE_BG)
line(24, 820, 1576, 820)
txt(44, 832, "队列", 14, TEXT, True)
txt(90, 835, "3 个任务  ·  1 完成  ·  2 进行中", 11.5, SUB)
# queue buttons
for i, (s, wdt) in enumerate([("开始", 54), ("暂停", 54), ("取消", 54), ("清空", 54)]):
    bx = 1160 + i * 62
    rr((bx, 828, bx + wdt, 852), 5, "#FFFFFF", BORDER)
    txt(bx + wdt / 2, 840, s, 11, TEXT, anchor="mm")
# table header
line(24, 858, 1576, 858)
for tx, s in [(44, "文件名"), (420, "状态"), (560, "进度"), (900, "输出"), (1120, "耗时"), (1240, "错误")]:
    txt(tx, 864, s, 10.5, MUTED, True)
# rows
rows = [
    ("photo_2026_12.jpg", "完成", 100, "photo_2026_12.webp", "0.4 s", ""),
    ("photo_2026_11.jpg", "编码中", 72, "photo_2026_11.webp", "—", ""),
    ("cover.webp", "等待中", 0, "cover.png", "—", ""),
]
y = 886
for i, (name, st, pct, out, tm, err) in enumerate(rows):
    if i % 2 == 0:
        d.rectangle((24, y - 2, 1576, y + 20), fill="#FFFFFF")
    txt(44, y, name, 11.5, TEXT)
    color = GREEN if st == "完成" else (ACCENT if st == "编码中" else MUTED)
    d.ellipse((420, y + 4, 428, y + 12), fill=color)
    txt(436, y, st, 11, color)
    # progress
    line(560, y + 8, 820, y + 8, "#E2E7EE", 5)
    if pct:
        line(560, y + 8, 560 + 260 * pct / 100, y + 8, ACCENT, 5)
    txt(830, y, f"{pct}%", 10.5, SUB)
    txt(900, y, out, 11, SUB)
    txt(1120, y, tm, 11, SUB)
    if err:
        txt(1240, y, err, 11, "#CF222E")
    y += 22

# Status bar
d.rectangle((24, 948, 1576, 976), fill="#F7F9FC")
line(24, 948, 1576, 948)
txt(44, 956, "4000 × 3000  ·  JPEG  ·  sRGB  ·  100%", 10.5, SUB)
txt(1180, 956, "3 个任务  ·  内存 128 MB", 10.5, SUB)
txt(1480, 956, "就绪", 10.5, GREEN)

img.save(ASSETS / "amickpic-main-window.png", "PNG")
print("wrote", ASSETS / "amickpic-main-window.png")

# A simplified SVG version (editable, same layout)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000">
<rect width="1600" height="1000" fill="{BG}"/>
<rect x="24" y="24" width="1552" height="952" rx="14" fill="{WIN}" stroke="{BORDER}"/>
<rect x="24" y="24" width="1552" height="52" rx="14" fill="#F7F9FC"/>
<rect x="24" y="60" width="1552" height="16" fill="#F7F9FC"/>
<line x1="24" y1="76" x2="1576" y2="76" stroke="{BORDER}"/>
<circle cx="51" cy="49" r="7" fill="#FF5F57"/><circle cx="73" cy="49" r="7" fill="#FEBC2E"/><circle cx="95" cy="49" r="7" fill="#28C840"/>
<text x="132" y="53" font-family="Microsoft YaHei, sans-serif" font-size="14" font-weight="700" fill="{TEXT}">Amick Pic</text>
<text x="230" y="53" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{SUB}">—  photo_2026_12.jpg</text>
<line x1="24" y1="108" x2="1576" y2="108" stroke="{BORDER}"/>
<text x="48" y="97" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">文件</text>
<text x="104" y="97" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">编辑</text>
<text x="160" y="97" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">视图</text>
<text x="216" y="97" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">转换</text>
<text x="272" y="97" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">帮助</text>
<rect x="24" y="108" width="1552" height="52" fill="#FFFFFF"/>
<line x1="24" y1="160" x2="1576" y2="160" stroke="{BORDER}"/>
<rect x="44" y="120" width="88" height="30" rx="6" fill="{ACCENT}"/>
<text x="64" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700" fill="#FFFFFF">打开</text>
<rect x="144" y="120" width="96" height="30" rx="6" fill="#F2F5F9"/><text x="156" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">保存副本</text>
<rect x="252" y="120" width="96" height="30" rx="6" fill="#F2F5F9"/><text x="264" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">批量转换</text>
<line x1="364" y1="124" x2="364" y2="146" stroke="{BORDER}"/>
<rect x="378" y="120" width="32" height="30" rx="6" fill="#F2F5F9"/><text x="394" y="141" font-family="Microsoft YaHei, sans-serif" font-size="18" fill="{TEXT}">‹</text>
<rect x="418" y="120" width="32" height="30" rx="6" fill="#F2F5F9"/><text x="434" y="141" font-family="Microsoft YaHei, sans-serif" font-size="18" fill="{TEXT}">›</text>
<rect x="480" y="120" width="32" height="30" rx="6" fill="#F2F5F9"/><text x="496" y="141" font-family="Microsoft YaHei, sans-serif" font-size="16" fill="{TEXT}">−</text>
<rect x="518" y="120" width="36" height="30" rx="6" fill="#FFFFFF" stroke="{BORDER}"/><text x="536" y="140" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}" text-anchor="middle">100%</text>
<rect x="560" y="120" width="32" height="30" rx="6" fill="#F2F5F9"/><text x="576" y="141" font-family="Microsoft YaHei, sans-serif" font-size="16" fill="{TEXT}">+</text>
<rect x="612" y="120" width="64" height="30" rx="6" fill="#F2F5F9"/><text x="624" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">适应</text>
<rect x="682" y="120" width="54" height="30" rx="6" fill="#F2F5F9"/><text x="694" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">1:1</text>
<rect x="742" y="120" width="64" height="30" rx="6" fill="#F2F5F9"/><text x="754" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">旋转</text>
<rect x="812" y="120" width="64" height="30" rx="6" fill="#F2F5F9"/><text x="824" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">全屏</text>
<rect x="1380" y="120" width="72" height="30" rx="6" fill="#F2F5F9"/><text x="1396" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">检查器</text>
<rect x="1462" y="120" width="84" height="30" rx="6" fill="#F2F5F9"/><text x="1480" y="140" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{TEXT}">队列</text>
<rect x="24" y="160" width="300" height="660" fill="#FAFBFD"/><line x1="324" y1="160" x2="324" y2="820" stroke="{BORDER}"/>
<text x="44" y="190" font-family="Microsoft YaHei, sans-serif" font-size="12" font-weight="700" fill="{MUTED}">文件夹</text>
<text x="62" y="228" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700" fill="{TEXT}">图片</text>
<text x="80" y="256" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{SUB}">2026</text>
<rect x="36" y="270" width="276" height="26" rx="6" fill="{ACCENT_SOFT}"/><rect x="36" y="270" width="3" height="26" fill="{ACCENT}"/><text x="98" y="288" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700" fill="{TEXT}">旅行</text>
<text x="98" y="316" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{SUB}">导出</text>
<text x="80" y="344" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{SUB}">工作</text>
<text x="62" y="372" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="{SUB}">下载</text>
<line x1="36" y1="374" x2="312" y2="374" stroke="{BORDER}"/>
<text x="44" y="402" font-family="Microsoft YaHei, sans-serif" font-size="12" font-weight="700" fill="{MUTED}">文件</text><text x="80" y="402" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{MUTED}">12</text>
<rect x="36" y="412" width="276" height="54" rx="7" fill="{ACCENT_SOFT}"/><rect x="36" y="412" width="3" height="54" fill="{ACCENT}"/>
<rect x="48" y="418" width="38" height="38" rx="5" fill="#DDE5F2"/><polygon points="54,450 66,430 78,450" fill="#9FB3D1"/><circle cx="76" cy="429" r="4" fill="#F2C94C"/>
<text x="98" y="432" font-family="Microsoft YaHei, sans-serif" font-size="12" font-weight="700" fill="{TEXT}">photo_2026_12.jpg</text><text x="98" y="451" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{MUTED}">JPEG · 4000×3000</text>
<text x="98" y="492" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}">photo_2026_11.jpg</text><text x="98" y="511" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{MUTED}">JPEG · 4000×3000</text>
<text x="98" y="552" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}">cover.webp</text><text x="98" y="571" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{MUTED}">WebP · 2400×1600</text>
<text x="98" y="612" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}">logo.png</text><text x="98" y="631" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{MUTED}">PNG · 1024×1024</text>
<text x="98" y="672" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}">logo.svg</text><text x="98" y="691" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{MUTED}">SVG · 矢量 · 512×512</text><rect x="276" y="665" width="28" height="16" rx="7" fill="#E8F0FF"/><text x="290" y="677" font-family="Microsoft YaHei, sans-serif" font-size="9" font-weight="700" fill="{ACCENT}" text-anchor="middle">矢量</text>
<rect x="324" y="160" width="912" height="660" fill="#1B1D21"/>
<rect x="370" y="200" width="820" height="560" rx="10" fill="#1D3349"/>
<circle cx="930" cy="330" r="55" fill="#F6C177"/>
<polygon points="370,540 520,360 670,540" fill="#3C5674"/><polygon points="560,560 760,300 960,560" fill="#2C4058"/><polygon points="850,560 1010,390 1190,560" fill="#24384E"/>
<rect x="370" y="540" width="820" height="220" fill="#1D3349"/>
<rect x="386" y="216" width="318" height="30" rx="6" fill="#000000"/><text x="398" y="236" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="#FFFFFF">photo_2026_12.jpg  ·  4000 × 3000</text>
<rect x="1078" y="716" width="96" height="30" rx="8" fill="#000000"/><text x="1126" y="736" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="#FFFFFF" text-anchor="middle">100%</text>
<text x="1256" y="192" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700" fill="{ACCENT}">转换</text><line x1="1312" y1="198" x2="1356" y2="198" stroke="{ACCENT}"/>
<text x="1256" y="235" font-family="Microsoft YaHei, sans-serif" font-size="15" font-weight="700" fill="{TEXT}">输出设置</text>
<text x="1256" y="264" font-family="Microsoft YaHei, sans-serif" font-size="11.5" font-weight="700" fill="{SUB}">输出格式</text>
<rect x="1256" y="272" width="300" height="32" rx="6" fill="#F7F9FC" stroke="{BORDER}"/><text x="1266" y="293" font-family="Microsoft YaHei, sans-serif" font-size="12.5" fill="{TEXT}">WebP</text><text x="1536" y="293" font-family="Microsoft YaHei, sans-serif" font-size="11.5" fill="{MUTED}" text-anchor="end">有损</text>
<text x="1256" y="328" font-family="Microsoft YaHei, sans-serif" font-size="11.5" font-weight="700" fill="{SUB}">质量</text>
<line x1="1256" y1="340" x2="1504" y2="340" stroke="#DCE2EA" stroke-width="4"/><line x1="1256" y1="340" x2="1452" y2="340" stroke="{ACCENT}" stroke-width="4"/><circle cx="1452" cy="340" r="6" fill="{ACCENT}"/>
<text x="1548" y="345" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700" fill="{TEXT}" text-anchor="end">82</text>
<text x="1256" y="396" font-family="Microsoft YaHei, sans-serif" font-size="11.5" font-weight="700" fill="{SUB}">尺寸</text>
<rect x="1256" y="404" width="108" height="32" rx="6" fill="#F7F9FC" stroke="{BORDER}"/><text x="1266" y="425" font-family="Microsoft YaHei, sans-serif" font-size="12.5" fill="{TEXT}">长边</text>
<rect x="1372" y="404" width="184" height="32" rx="6" fill="#F7F9FC" stroke="{BORDER}"/><text x="1382" y="425" font-family="Microsoft YaHei, sans-serif" font-size="12.5" fill="{TEXT}">1920</text><text x="1544" y="425" font-family="Microsoft YaHei, sans-serif" font-size="11.5" fill="{MUTED}" text-anchor="end">px</text>
<text x="1256" y="462" font-family="Microsoft YaHei, sans-serif" font-size="11.5" font-weight="700" fill="{SUB}">元数据</text>
<rect x="1256" y="470" width="300" height="32" rx="6" fill="#F7F9FC" stroke="{BORDER}"/><text x="1266" y="491" font-family="Microsoft YaHei, sans-serif" font-size="12.5" fill="{TEXT}">保留安全子集</text>
<text x="1256" y="514" font-family="Microsoft YaHei, sans-serif" font-size="11.5" font-weight="700" fill="{SUB}">输出到</text>
<rect x="1256" y="522" width="236" height="32" rx="6" fill="#F7F9FC" stroke="{BORDER}"/><text x="1266" y="543" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}">~/Pictures/导出</text>
<rect x="1500" y="522" width="56" height="32" rx="6" fill="#F2F5F9"/><text x="1528" y="543" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}" text-anchor="middle">选择</text>
<text x="1256" y="574" font-family="Microsoft YaHei, sans-serif" font-size="11.5" font-weight="700" fill="{SUB}">文件名</text>
<rect x="1256" y="582" width="300" height="32" rx="6" fill="#F7F9FC" stroke="{BORDER}"/><text x="1266" y="603" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{TEXT}">{{name}}_{{width}}</text>
<rect x="1256" y="630" width="300" height="40" rx="6" fill="#F0F8F3"/><text x="1268" y="655" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="{GREEN}">预计 约 180 KB · 1920 × 1440</text>
<rect x="1256" y="690" width="300" height="40" rx="7" fill="{ACCENT}"/><text x="1406" y="715" font-family="Microsoft YaHei, sans-serif" font-size="14" font-weight="700" fill="#FFFFFF" text-anchor="middle">转换为 WebP</text>
<text x="1256" y="752" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{MUTED}">Ctrl+Enter 开始 · 转换后可打开所在文件夹</text>
<rect x="24" y="820" width="1552" height="128" fill="{QUEUE_BG}"/><line x1="24" y1="820" x2="1576" y2="820" stroke="{BORDER}"/>
<text x="44" y="846" font-family="Microsoft YaHei, sans-serif" font-size="14" font-weight="700" fill="{TEXT}">队列</text><text x="90" y="846" font-family="Microsoft YaHei, sans-serif" font-size="11.5" fill="{SUB}">3 个任务 · 1 完成 · 2 进行中</text>
<text x="44" y="874" font-family="Microsoft YaHei, sans-serif" font-size="10.5" font-weight="700" fill="{MUTED}">文件名</text><text x="420" y="874" font-family="Microsoft YaHei, sans-serif" font-size="10.5" font-weight="700" fill="{MUTED}">状态</text><text x="560" y="874" font-family="Microsoft YaHei, sans-serif" font-size="10.5" font-weight="700" fill="{MUTED}">进度</text><text x="900" y="874" font-family="Microsoft YaHei, sans-serif" font-size="10.5" font-weight="700" fill="{MUTED}">输出</text><text x="1120" y="874" font-family="Microsoft YaHei, sans-serif" font-size="10.5" font-weight="700" fill="{MUTED}">耗时</text>
<text x="44" y="898" font-family="Microsoft YaHei, sans-serif" font-size="11.5" fill="{TEXT}">photo_2026_12.jpg</text><circle cx="424" cy="894" r="4" fill="{GREEN}"/><text x="436" y="898" font-family="Microsoft YaHei, sans-serif" font-size="11" fill="{GREEN}">完成</text><line x1="560" y1="894" x2="820" y2="894" stroke="{ACCENT}" stroke-width="5"/><text x="830" y="898" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{SUB}">100%</text><text x="900" y="898" font-family="Microsoft YaHei, sans-serif" font-size="11" fill="{SUB}">photo_2026_12.webp</text><text x="1120" y="898" font-family="Microsoft YaHei, sans-serif" font-size="11" fill="{SUB}">0.4 s</text>
<text x="44" y="920" font-family="Microsoft YaHei, sans-serif" font-size="11.5" fill="{TEXT}">photo_2026_11.jpg</text><circle cx="424" cy="916" r="4" fill="{ACCENT}"/><text x="436" y="920" font-family="Microsoft YaHei, sans-serif" font-size="11" fill="{ACCENT}">编码中</text><line x1="560" y1="916" x2="820" y2="916" stroke="#E2E7EE" stroke-width="5"/><line x1="560" y1="916" x2="747" y2="916" stroke="{ACCENT}" stroke-width="5"/><text x="830" y="920" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{SUB}">72%</text><text x="900" y="920" font-family="Microsoft YaHei, sans-serif" font-size="11" fill="{SUB}">photo_2026_11.webp</text>
<text x="44" y="942" font-family="Microsoft YaHei, sans-serif" font-size="11.5" fill="{TEXT}">cover.webp</text><circle cx="424" cy="938" r="4" fill="{MUTED}"/><text x="436" y="942" font-family="Microsoft YaHei, sans-serif" font-size="11" fill="{MUTED}">等待中</text><line x1="560" y1="938" x2="820" y2="938" stroke="#E2E7EE" stroke-width="5"/><text x="830" y="942" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{SUB}">0%</text><text x="900" y="942" font-family="Microsoft YaHei, sans-serif" font-size="11" fill="{SUB}">cover.png</text>
<rect x="24" y="948" width="1552" height="28" fill="#F7F9FC"/><line x1="24" y1="948" x2="1576" y2="948" stroke="{BORDER}"/>
<text x="44" y="966" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{SUB}">4000 × 3000 · JPEG · sRGB · 100%</text><text x="1180" y="966" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{SUB}">3 个任务 · 内存 128 MB</text><text x="1480" y="966" font-family="Microsoft YaHei, sans-serif" font-size="10.5" fill="{GREEN}">就绪</text>
</svg>'''
(ASSETS / "amickpic-main-window.svg").write_text(svg, encoding="utf-8")
print("wrote", ASSETS / "amickpic-main-window.svg")

