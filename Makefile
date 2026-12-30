.PHONY: all clean

include $(TOPDIR)/rules.mk

PKG_NAME:=luci-theme-cream
PKG_VERSION:=1.3.9
PKG_RELEASE:=1
PKG_LICENSE:=Apache-2.0
PKG_MAINTAINER:=seayang888 <sniumail@gmail.com>

LUCI_TITLE:=LuCI Cream themes (奶油风双主题 · 淡蓝 + 粉紫)
LUCI_DEPENDS:=+luci-base

# CSS 由 src/ 拼接而成，详见 tools/build.py / README
# htdocs、ucode、root 三个目录会被 luci.mk 自动安装到 /www、/usr/share/ucode、/

define Package/$(PKG_NAME)/postinst
#!/bin/sh
[ -n "$${IPKG_INSTROOT}" ] || {
	[ -x /etc/uci-defaults/80_luci-theme-cream ] && /etc/uci-defaults/80_luci-theme-cream
	rm -f /tmp/luci-indexcache* 2>/dev/null
}
endef

define Package/$(PKG_NAME)/prerm
#!/bin/sh
[ -n "$${IPKG_INSTROOT}" ] || {
	[ "$$(uci -q get luci.main.mediaurlbase)" = "/luci-static/cream" ] && {
		uci -q set luci.main.mediaurlbase='/luci-static/bootstrap'
	}
	uci -q delete luci.themes.Cream
	uci -q delete luci.themes.Rose
	uci -q commit luci
	rm -f /tmp/luci-indexcache* 2>/dev/null
}
endef

include $(TOPDIR)/feeds/luci/luci.mk

# call BuildPackage - OpenWrt buildroot signature
