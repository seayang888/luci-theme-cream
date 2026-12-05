#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把淡蓝皮肤（src/cream.css）按色相重映射成粉紫皮肤（src/cream-rose.css）。

思路沿用 1.0.6 换色的做法：只动色相，明度/饱和度基本保留，这样字号、间距、
阴影层次全部不变，只是整体从蓝调到 1.0.5 的「暖奶油 + 粉紫」。

映射规则（只处理落在蓝青区 h∈[170,260] 的颜色，语义色绿/黄/红天然不受影响）：
  - 很亮的（l>=88）→ 暖奶油 h=28，饱和度压到 55%，对应 1.0.5 的 #fdf7f2 底
  - 低饱和的中性灰蓝（s<30）→ 暖灰紫 h=333，饱和度压到 45%，对应 #6b5862 / #9c8791
  - 其余彩色 → 色相 +110°，211°(蓝) → 321°(粉)，192°(青) → 302°(紫)

用法：python3 tools/retint.py   （build.py 会自动调用，不必手动跑）
"""
import colorsys
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "src", "cream.css")
DST = os.path.join(REPO, "src", "cream-rose.css")

HEX = re.compile(r"#([0-9a-fA-F]{6})\b")
RGB = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)")


def retint(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    hd = h * 360
    if not (170 <= hd <= 260):
        return r, g, b
    if l * 100 <= 42:
        # 深色文字/描边：转成暖灰墨色，别染成粉，否则标题会发粉变轻
        nr, ng, nb = colorsys.hls_to_rgb(338 / 360, l, min(0.26, s * 0.45))
        return max(0, min(255, round(nr * 255))), max(0, min(255, round(ng * 255))), max(0, min(255, round(nb * 255)))
    if l * 100 >= 88:
        nh, ns = 18, s * 0.55
    elif s * 100 < 30:
        nh, ns = 333, s * 0.45
    else:
        # 彩色：色相 +110° 转粉紫，同时往 1.0.5 那种「浅而柔」压一档
        # 色相往粉端再压：蓝 211° → 343°，青 192° → 324°
        nh = (hd + 132) % 360
        ns = s * 1.16
        l = l * 0.62 + 0.32
    nr, ng, nb = colorsys.hls_to_rgb(nh / 360, l, ns)
    cl = lambda v: max(0, min(255, round(v * 255)))   # 防止四舍五入到 256 产生 7 位色值
    return cl(nr), cl(ng), cl(nb)


def hex_sub(m):
    v = m.group(1)
    r, g, b = retint(int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))
    return "#%02x%02x%02x" % (r, g, b)


def rgb_sub(m):
    r, g, b = retint(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return "rgb(%d, %d, %d" % (r, g, b)  # 保留原来的 ")" 或 ",.xx)"


def main():
    css = open(SRC, encoding="utf-8").read()
    css = HEX.sub(hex_sub, css)
    css = RGB.sub(rgb_sub, css)
    # 雪花图标原本靠 hue-rotate(170deg) 染成淡蓝，粉紫版转到 280°
    css = css.replace("hue-rotate(170deg)", "hue-rotate(280deg)")
    banner = ("/* ==========================================================================\n"
              "   LuCI Cream Rose — 由 tools/retint.py 从 src/cream.css 自动生成，勿手改\n"
              "   暖奶油底 · 粉紫渐变 · 结构与 cream 完全一致\n"
              "   ========================================================================== */\n")
    css = banner + css.split("*/", 1)[1].lstrip("\n") if css.startswith("/*") else banner + css
    open(DST, "w", encoding="utf-8").write(css)
    print("wrote", DST)


if __name__ == "__main__":
    main()
