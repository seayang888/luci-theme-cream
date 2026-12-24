#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
luci-theme-cream —— 不依赖 OpenWrt SDK 的打包脚本（只用 Python 标准库）。

做三件事：
  1. 把 src/cascade-base.css + src/cream.css 拼成 htdocs/.../cascade.css
  2. 按 ipk 的目录布局 (htdocs -> /www, ucode -> /usr/share/ucode, root -> /) 暂存
  3. 用 ar + tar.gz 手写 ipk，输出到 dist/

用法：python3 tools/build.py
"""
import gzip
import io
import os
import re
import shutil
import sys
import tarfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(REPO, "dist")
STAGE = os.path.join(REPO, "build", "pkgroot")
STAMP = 1764521400  # 固定 mtime，保证可重复构建

# root/etc 下的目录 => ipk 内的绝对路径
MAP = [("htdocs", "www"), ("ucode", "usr/share/ucode"), ("root", "")]

EXEC = ("postinst", "preinst", "postrm", "prerm", "config")
TEXT_EXT = (".ut", ".js", ".css", ".svg", ".sh", "")


def meta():
    """从 Makefile 读版本号，避免两处维护"""
    mk = open(os.path.join(REPO, "Makefile"), encoding="utf-8").read()
    get = lambda k: re.search(r"^%s:=\s*(\S+)" % k, mk, re.M).group(1)
    return get("PKG_NAME"), get("PKG_VERSION"), get("PKG_RELEASE")


SKINS = [("cream", "cream.css"), ("cream-rose", "cream-rose.css")]

# 每套皮肤的 favicon/logo 配色（渐变起止 + 中心圆点）：蓝 / 粉，跟主题同色系
LOGO_COLORS = {
    "cream": ("#bfdcf5", "#8fb8e8", "#8ec4ee"),
    "cream-rose": ("#fbc9de", "#ef93b6", "#f2a1c0"),
}

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
	<defs>
		<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
			<stop offset="0" stop-color="{c0}"/>
			<stop offset="1" stop-color="{c1}"/>
		</linearGradient>
	</defs>
	<rect x="0" y="0" width="64" height="64" rx="18" fill="url(#bg)"/>
	<g fill="#ffffff">
		<ellipse cx="32" cy="21" rx="6.4" ry="10"/>
		<ellipse cx="32" cy="43" rx="6.4" ry="10"/>
		<ellipse cx="21" cy="32" rx="10" ry="6.4"/>
		<ellipse cx="43" cy="32" rx="10" ry="6.4"/>
	</g>
	<circle cx="32" cy="32" r="5.4" fill="{c2}"/>
</svg>
"""


def build_css():
    """两套皮肤：cream（淡蓝）与 cream-rose（粉紫），共用同一份 bootstrap 底座。"""
    base = open(os.path.join(REPO, "src", "cascade-base.css"), "rb").read()
    out = []
    for theme, skin in SKINS:
        skincss = open(os.path.join(REPO, "src", skin), "rb").read()
        dst = os.path.join(REPO, "htdocs", "luci-static", theme, "cascade.css")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(base + b"\n\n" + skincss)
        # favicon 也按皮肤换色，否则切到 Rose 标签页图标还是蓝的
        c0, c1, c2 = LOGO_COLORS[theme]
        logo = os.path.join(os.path.dirname(dst), "logo.svg")
        open(logo, "w", encoding="utf-8").write(LOGO_SVG.format(c0=c0, c1=c1, c2=c2))
        out.append(dst)
    return out[0]


def stage():
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    for src, prefix in MAP:
        base = os.path.join(REPO, src)
        if not os.path.isdir(base):
            continue
        for dp, _, files in os.walk(base):
            for f in files:
                full = os.path.join(dp, f)
                rel = os.path.relpath(full, base)
                out = os.path.join(STAGE, prefix, rel) if prefix else os.path.join(STAGE, rel)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                shutil.copy2(full, out)

    # control.tar.gz 内容
    pkg, ver, rel = meta()
    ctl = os.path.join(REPO, "build", "CONTROL")
    os.makedirs(ctl, exist_ok=True)
    open(os.path.join(ctl, "control"), "w", encoding="utf-8").write(
        "Package: %s\n"
        "Version: %s-r%s\n"
        "Depends: luci-base, luci-theme-bootstrap\n"
        "Source: %s\n"
        "SourceName: %s\n"
        "License: Apache-2.0\n"
        "Section: luci\n"
        "Architecture: all\n"
        "Installed-Size: 200\n"
        "Maintainer: seayang888 <sniumail@gmail.com>\n"
        "Description: LuCI Cream theme - 奶油风主题（淡蓝版），圆角虚线卡片 + 淡蓝渐变导航。\n"
        " 基于 luci-theme-bootstrap 的布局与运行逻辑重绘皮肤，适用于 OpenWrt /\n"
        " ImmortalWrt 23.05 及以上（ucode 模板）版本。\n" % (pkg, ver, rel, pkg, pkg)
    )
    for name in ("postinst", "prerm"):
        shutil.copy2(os.path.join(REPO, "tools", "pkg", name), os.path.join(ctl, name))

    # 统一换行符，防止 CRLF 让 shell 脚本在路由器上跑不起来
    for dp, _, files in os.walk(os.path.join(REPO, "build")):
        for f in files:
            p = os.path.join(dp, f)
            if os.path.splitext(p)[1].lower() in TEXT_EXT:
                data = open(p, "rb").read().replace(b"\r\n", b"\n")
                open(p, "wb").write(data)


def _dir_entry(tar, name):
    ti = tarfile.TarInfo(name)
    ti.type, ti.mode, ti.mtime = tarfile.DIRTYPE, 0o755, STAMP
    ti.uid = ti.gid = 0
    ti.uname = ti.gname = "root"
    tar.addfile(ti)


def _file_entry(tar, name, data, mode=0o644):
    ti = tarfile.TarInfo(name)
    ti.size, ti.mode, ti.mtime = len(data), mode, STAMP
    ti.uid = ti.gid = 0
    ti.uname = ti.gname = "root"
    tar.addfile(ti, io.BytesIO(data))


def _gz_tar(build):
    """gzip 压缩的 tar，mtime 固定，保证可重复构建"""
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as tar:
            build(tar)
    return buf.getvalue()


def tree_tar_gz(base):
    """把目录打成 tar.gz，条目以 ./ 开头（与 OpenWrt ipkg-build 一致）"""
    def build(tar):
        _dir_entry(tar, "./")
        for dp, dns, fns in os.walk(base):
            dns.sort()
            for d in dns:
                rel = "./" + os.path.relpath(os.path.join(dp, d), base).replace("\\", "/")
                _dir_entry(tar, rel + "/")
            for f in sorted(fns):
                full = os.path.join(dp, f)
                rel = "./" + os.path.relpath(full, base).replace("\\", "/")
                mode = 0o755 if (os.path.basename(rel) in EXEC
                                 or rel.startswith("./etc/uci-defaults/")
                                 or rel.startswith("./usr/libexec/rpcd/")
                                 or rel.endswith(".sh")) else 0o644
                _file_entry(tar, rel, open(full, "rb").read(), mode)
    return _gz_tar(build)


def ipk(data_tar, control_tar):
    """
    OpenWrt 的 ipk 是「gzip 压缩的 tar」外壳，内含三个文件：
        ./debian-binary  内容 2.0\\n
        ./data.tar.gz
        ./control.tar.gz
    注意：这不是 Debian 的 ar 格式，opkg 只认这种 tar 外壳。
    """
    def build(tar):
        _file_entry(tar, "./debian-binary", b"2.0\n")
        _file_entry(tar, "./data.tar.gz", data_tar)
        _file_entry(tar, "./control.tar.gz", control_tar)
    return _gz_tar(build)


def main():
    pkg, ver, rel = meta()
    build_css()
    stage()
    blob = ipk(
        tree_tar_gz(STAGE),
        tree_tar_gz(os.path.join(REPO, "build", "CONTROL")),
    )
    os.makedirs(DIST, exist_ok=True)
    dest = os.path.join(DIST, "%s_%s-r%s_all.ipk" % (pkg, ver, rel))
    open(dest, "wb").write(blob)
    print("built %s (%d bytes)" % (dest, len(blob)))
    return 0


if __name__ == "__main__":
    sys.exit(main())