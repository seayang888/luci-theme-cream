#!/bin/sh
# ---------------------------------------------------------------------------
# 打出 OpenWrt 25.x（apk 包管理器）用的 .apk
#
# OpenWrt 25.12 起用 apk 取代 opkg，包格式也从 ipk（ar 归档）换成 apk-tools 3
# 的 ADB 格式（文件头是魔数 "ADBd"），不能拿 ipk 改名冒充。
# 这里不去编译 SDK，而是直接调用 apk-tools 自带的 `mkpkg`，几十毫秒就出一个
# 结构正确的包，CI 和本地（Linux / WSL）都能跑。
#
# 依赖：curl、tar、python3 不需要；chown 需要 root 或 sudo（包内 uid/gid 要落成
# root:root，否则装到路由器上文件属主会是构建机的用户名）。
#
#   ./tools/build_apk.sh            产物在 dist/
# ---------------------------------------------------------------------------
set -eu

REPO=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$REPO"

VER=$(sed -n 's/^PKG_VERSION:=//p' Makefile | head -1 | tr -d ' \r')
REL=$(sed -n 's/^PKG_RELEASE:=//p' Makefile | head -1 | tr -d ' \r')
NAME=$(sed -n 's/^PKG_NAME:=//p' Makefile | head -1 | tr -d ' \r')
[ -n "$VER" ] && [ -n "$REL" ] && [ -n "$NAME" ] || { echo "读不到 Makefile 里的版本信息" >&2; exit 1; }

WORK=${WORK:-$REPO/.build-apk}
CACHE=${CACHE:-$REPO/.cache}

# 包内属主要落成 root:root，后面 rm/chown 都要用它
SUDO=
if [ "$(id -u)" != "0" ]; then
	if command -v sudo >/dev/null 2>&1; then SUDO=sudo; fi
fi
APK="$CACHE/apk.static"
ALPINE_BASE=https://dl-cdn.alpinelinux.org/alpine/edge/main/x86_64

# --- 1. 取一份静态 apk-tools 3（自带 mkpkg） ------------------------------
if [ ! -x "$APK" ]; then
	mkdir -p "$CACHE"
	pkg=$(curl -fsSL "$ALPINE_BASE/" \
		| grep -o 'apk-tools-static-[0-9][0-9.]*-r[0-9]*\.apk' | sort -uV | tail -1)
	[ -n "$pkg" ] || { echo "找不到 apk-tools-static 包" >&2; exit 1; }
	echo ">>> 下载 $pkg"
	curl -fsSL -o "$CACHE/apk-tools-static.apk" "$ALPINE_BASE/$pkg"
	rm -rf "$CACHE/apk-tools-static" && mkdir -p "$CACHE/apk-tools-static"
	tar -xzf "$CACHE/apk-tools-static.apk" -C "$CACHE/apk-tools-static" 2>/dev/null || \
		tar -xf "$CACHE/apk-tools-static.apk" -C "$CACHE/apk-tools-static"
	cp "$CACHE/apk-tools-static/sbin/apk.static" "$APK"
	chmod +x "$APK"
fi
"$APK" --version | head -1

# --- 2. 拼出包内文件树 ----------------------------------------------------
$SUDO rm -rf "$WORK"
ROOT="$WORK/root"
mkdir -p "$ROOT"

cp -a htdocs/.                     "$ROOT/www/"
mkdir -p "$ROOT/usr/share/ucode"
cp -a ucode/.                      "$ROOT/usr/share/ucode/"
cp -a root/etc                     "$ROOT/"

# 权限兜底：Windows / 某些检出方式会丢 exec 位，apk 按文件系统权限入包，
# 丢了就会打成 0644，装完 uci-defaults 不执行、主题不注册。
find "$ROOT" -type d -exec chmod 755 {} +
find "$ROOT" -type f -exec chmod 644 {} +
chmod 755 "$ROOT/etc/uci-defaults/80_luci-theme-cream"

# --- 3. 安装脚本：apk 的执行时机和参数与 ipk 不同 -------------------------
# apk 的 pre-deinstall 不带 opkg 的 "remove" 参数，去掉那行判断
mkdir -p "$WORK/scripts"
# 关键：apk-tools 3 升级时只跑 pre-upgrade / post-upgrade，不会回落到
# post-install（opkg 那边 postinst 是升级也会跑的，所以以前没踩到）。
# 只挂 post-install 的话，"装过旧版再装新版"这条路什么都不会执行，
# 包安装显示 OK，主题却一个字节都没注册 —— 1.0.8 就栽在这。
cp tools/pkg/postinst "$WORK/scripts/post-install"
cp tools/pkg/postinst "$WORK/scripts/post-upgrade"
sed 's/^\[ "\$1" = "remove" \] || exit 0$//' tools/pkg/prerm > "$WORK/scripts/pre-deinstall"
chmod 755 "$WORK"/scripts/*

# --- 4. 属主必须落成 root:root -------------------------------------------
if [ "$(id -u)" != "0" ] && [ -z "$SUDO" ]; then
	echo "警告：非 root 且没有 sudo，包内文件属主会是 $(id -un)，装到路由器上可能不对" >&2
fi
$SUDO chown -R 0:0 "$ROOT"

# --- 5. 打包 --------------------------------------------------------------
mkdir -p dist
OUT="dist/${NAME}-${VER}-r${REL}.apk"
rm -f "$OUT"

# depends 是数组字段，多个依赖要一次性用空格传进去（重复给 --info 只会留下最后一个）
$SUDO "$APK" mkpkg -F "$ROOT" -o "$OUT" \
	--info "name:$NAME" \
	--info "version:${VER}-r${REL}" \
	--info "description:LuCI Cream theme - 奶油风主题（淡蓝版），圆角虚线卡片 + 淡蓝渐变导航" \
	--info "arch:noarch" \
	--info "license:Apache-2.0" \
	--info "origin:feeds/luci/themes/$NAME" \
	--info "maintainer:seayang888 <sniumail@gmail.com>" \
	--info "url:https://github.com/seayang888/$NAME" \
	--info "depends:luci-base libc" \
	--info "provides:luci-theme=${VER}-r${REL}" \
	--script "post-install:$WORK/scripts/post-install" \
	--script "post-upgrade:$WORK/scripts/post-upgrade" \
	--script "pre-deinstall:$WORK/scripts/pre-deinstall"

# --- 6. 自查：ADB 魔数 + 元数据 + 文件清单 -------------------------------
head -c3 "$OUT" | grep -q ADB || { echo "包不是 ADB 格式" >&2; exit 1; }
"$APK" adbdump "$OUT" | grep -q "name: $NAME" || { echo "元数据里没有包名" >&2; exit 1; }
# 升级路径也要能注册：post-upgrade 必须存在，否则装过旧版的机器升级后主题不生效
"$APK" adbdump "$OUT" | grep -q "post-upgrade:" || { echo "包里没有 post-upgrade，升级后主题不会注册" >&2; exit 1; }
# uci-defaults 必须是 0755，否则 post-install 里跑不起来
"$APK" adbdump "$OUT" | grep -A3 "name: 80_luci-theme-cream" | grep -q "mode: 0755" \
	|| { echo "80_luci-theme-cream 权限不是 0755，装完主题不会注册" >&2; exit 1; }

$SUDO rm -rf "$WORK"
echo ">>> $OUT ($(wc -c < "$OUT") bytes)"