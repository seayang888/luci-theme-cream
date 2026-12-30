# luci-theme-cream

> 奶油风 LuCI 主题 —— 淡蓝底色、蓝青渐变胶囊菜单、虚线圆角卡片。
>
> **1.0.6 起配色由「暖奶油 + 粉紫」改为「淡蓝冰感」**：布局、字号、圆角、虚线全部不变，只换色相。
> 语义色（成功绿 / 警告黄 / 危险红）保持原样，状态识别不受影响。
>
> 当前版本 **1.3.9**，一个包内含两套配色，装完在「系统 → 语言和界面 → 设计」里随时切换：
>
> | 主题名 | 配色 | 说明 |
> | --- | --- | --- |
> | `Cream` | 淡蓝冰感 | 默认 |
> | `Rose` | 暖奶油 + 粉紫 | 1.0.5 的配色，版式与 Cream 完全一致 |
>
> 两套共用同一份 bootstrap 底座和同一套模板，只有 `src/*.css` 皮肤层不同；
> `src/cream-rose.css` 由 `tools/retint.py` 从 `src/cream.css` 按色相自动重映射生成。

![preview](docs/preview.png)

登录页（本地图库随机壁纸 + 左侧满高磨砂竖栏，与 argon 主题同位置）：

![login](docs/cream-bg-login.jpg)

`Rose` 配色（暖奶油底 + 玫粉渐变，版式与 Cream 完全一致）：

| 桌面 | 登录页 |
| --- | --- |
| ![rose](docs/rose.png) | ![login-rose](docs/login-rose.png) |

OpenWrt / ImmortalWrt 的 Web 管理界面（LuCI）换肤主题。整个包只有一个纯前端皮肤：
不需要编译 C 代码、`Architecture: all`、安装包约 70 KB，x86 / ARM / MIPS 全都通用。

## 特性

- **淡蓝视觉**：冷白蓝底 + 蓝青渐变，卡片用虚线描边 + 大圆角，长时间看不累眼
- **侧栏导航**：分组可折叠、当前页自动展开并高亮、按路由名映射图标
- **自适应**：≥1180px 宽屏把「键 / 值」信息排成两列（一屏看到双倍信息量），
  窄屏自动单列，≤854px 手机端侧栏变成抽屉
- **不破坏功能**：皮肤是叠在官方 bootstrap 样式表之上的一层，
  CBI 表单、表格、状态页、第三方 app 的自定义页面都照常工作
- **登录页**单独重绘：整屏壁纸打底（来自本机图库，服务端随机选图），左侧一条满高磨砂竖栏（宽 26rem、距左 5%，与 argon 经典登录页同位置）放登录卡片，卡片仍是本主题的淡蓝圆角虚线风格；图库为空时退回各自的渐变
- **状态 → 概览仪表盘（1.3.7）**：把原生「系统 / 内存 / 存储 / 网络」四张键值卡换成一屏仪表盘——指标磁贴（CPU 使用率 / 温度·功耗、主频、上游吞吐、内存、连接数）、双列键值表、三栏卡（温度与主动控温 · 转发引擎与硬件卸载 · 核心服务运行矩阵）、内存 / 存储细分 + 网卡实时速率；Cream 用淡蓝配色、Rose 自动延续粉紫配色，其余结构与 Cream 完全一致。取数走只读 rpcd 脚本 `luci.cream_ov` + LuCI 现成只读 ubus 接口，每 5s 自行刷新；有 hwmon / cpufreq / RAPL / ethtool 的机器会多出温度·功耗、主频、功耗墙与网卡卸载，没有的机器对应位置显示「—」
- **无外部依赖**：图标用系统 emoji，不加载任何字体/图标 CDN，也不请求任何第三方图源（1.3.4 起登录页壁纸改成本机图库，离线路由器完全自足）

## 安装

先看路由器用哪个包管理器，两种格式不能混用：

```sh
apk --version 2>/dev/null && echo "→ 用 .apk"      # OpenWrt 25.12 及以后
opkg --version 2>/dev/null && echo "→ 用 .ipk"     # OpenWrt 24.10 及更早
```

### OpenWrt 25.12+ / ImmortalWrt 25.x：装 .apk

从 [Releases](../../releases) 下载 `luci-theme-cream-*-r1.apk`，固定直链：

```
https://github.com/seayang888/luci-theme-cream/releases/latest/download/luci-theme-cream.apk
```

```sh
scp luci-theme-cream-1.3.9-r1.apk root@192.168.1.1:/tmp/theme.apk
ssh root@192.168.1.1
apk add --allow-untrusted /tmp/theme.apk
```

`--allow-untrusted` 是必须的：这个包没拿 OpenWrt 官方密钥签名，apk 默认拒绝
未签名包。忽略那行 `UNTRUSTED signature` 警告即可，它只是提示来源未验证。

### OpenWrt 23.05 ~ 24.10：装 .ipk

从 [Releases](../../releases) 下载 `luci-theme-cream_*_all.ipk`。

固定直链（永远指向最新版，脚本里可以直接用）：

```
https://github.com/seayang888/luci-theme-cream/releases/latest/download/luci-theme-cream_all.ipk
```

装到路由器：

```sh
scp luci-theme-cream_1.3.9-r1_all.ipk root@192.168.1.1:/tmp/theme.ipk
ssh root@192.168.1.1
opkg install /tmp/theme.ipk
```

也可以在 LuCI 里 **系统 → 软件包 → 上传软件包** 安装。
装完浏览器 `Ctrl + F5` 强刷一次，避免旧 CSS 缓存。

> 已经装过旧版本？直接装新包会覆盖升级，`opkg install` 会自动处理版本替换。
> 早期版本有两个已修复的问题：`1.0.1` 及更早是 Debian `ar` 格式（opkg 报
> `Malformed package file`）；`1.0.2` 把模板装到了 `/usr/share/ucode/template/`，
> 少了一层 `luci`，会显示 `THEME FALLBACK`。请使用 **1.0.3 及以上**（当前最新 1.3.9）。

### 方式二：自己打包（不需要 OpenWrt SDK）

```sh
git clone https://github.com/seayang888/luci-theme-cream.git
cd luci-theme-cream
python3 tools/build.py          # ipk，产物在 dist/
./tools/build_apk.sh            # apk，产物在 dist/
```

两条命令都不需要 OpenWrt SDK。`build.py` 只要 Python 3，Windows / macOS / Linux
都能跑；`build_apk.sh` 需要 Linux 或 WSL（Windows 下用 `wsl ./tools/build_apk.sh`），
因为要执行 apk-tools 的静态二进制。

`build_apk.sh` 会自己从 Alpine 官方源拉一份 `apk.static` 缓存到 `.cache/`，
然后用它的 `mkpkg` 打包。为什么不能像 ipk 那样拿 Python 手写：OpenWrt 25.12 的
`.apk` 是 apk-tools 3 的 ADB 格式（文件头魔数 `ADBd`），里面是哈希过的分块结构，
和 tar 没半点关系，手写基本等于重写一个 apk。

产出的 `.ipk` 与官方 `ipkg-build` 完全同构 —— 是 **gzip 压缩的 tar 外壳**，里面三个文件：

```
./debian-binary      内容只有 2.0\n
./data.tar.gz        实际文件，条目以 ./ 开头、目录项在前
./control.tar.gz     含 ./control、./postinst、./prerm
```

> 注意这不是 Debian 的 `ar` 归档。用 `ar` 打包出的包 `dpkg-deb -I` 能读，
> 但opkg 会直接报 `pkg_init_from_file: Malformed package file`。
> CI 里有一段格式校验，就是专门防这个坑再次出现。

### 方式三：当 feed 用 SDK 编译

```sh
cd openwrt
echo "src-git cream https://github.com/seayang888/luci-theme-cream.git" >> feeds.conf.default
./scripts/feeds update cream
./scripts/feeds install luci-theme-cream
make menuconfig     # LuCI -> Themes -> luci-theme-cream
make package/luci-theme-cream/compile V=s
```

## 切换与卸载

- 切换：**系统 → 系统 → 语言和界面 → 设计**，选 `Cream`（淡蓝）或 `Rose`（粉紫），
  回退选 `Bootstrap`；切换后 `Ctrl + F5` 强刷
- 改配色：淡蓝改 `src/cream.css`，粉紫改 `tools/retint.py` 的映射规则后重新生成
- 卸载：`opkg remove luci-theme-cream`，会自动把界面切回 bootstrap 并注销主题项，不会白屏

## 兼容性

主题用的是 LuCI 的 **ucode 模板**（`.ut`），模板引擎是 LuCI 自 23.05 起才有的；更老的
分支只有 Lua 模板（`.htm`，`<% %>` 语法），本包在那些版本上装了也不会生效。

| 固件版本 | 包格式 | 状态 |
| --- | --- | --- |
| OpenWrt / ImmortalWrt **25.x** 及以后 | `.apk` | ✅ 实测可用（ImmortalWrt 25.x） |
| **24.10.x** | `.ipk` | ✅ 实测可用（ImmortalWrt 24.10.6） |
| **23.05.x** | `.ipk` | ✅ 实测可用（OpenWrt 23.05.5，真实 LuCI 运行时验证） |
| 22.03 / 21.02 / 19.07 及更早 | — | ❌ 不支持，这些分支没有 ucode 模板引擎 |

怎么自行判断一台机器行不行：看这个目录存不存在。

```sh
ls /usr/share/ucode/luci/template/themes/    # 有内容 = 23.05 及以后的 ucode 引擎
```

不存在就说明是老的 Lua 模板体系，装了会显示 `THEME FALLBACK` 或干脆没反应。
注册脚本会先探测该目录，探测不到就不切换主题，不会把现有界面弄坏。

| 项目 | 说明 |
| --- | --- |
| 架构 | `Architecture: all`，x86 / ARM / MIPS 通用 |
| 依赖 | `luci-base`、`luci-theme-bootstrap`（后者作兜底主题，系统默认自带） |
| 外部请求 | 无。壁纸来自本机 `/www/luci-static/cream/bg/`，图库空时用 CSS 渐变兜底 |

## 换壁纸

1.3.4 起壁纸是本机图库，后台「系统 → 壁纸（Cream / Rose）」可以直接上传，不再依赖任何外部图源。

- **两套图库**（1.3.6 起）：Cream（淡蓝）与 Rose（暖粉）风格不同，各用一个目录、各有一套「随机 / 固定」设置，互不影响：
  - Cream → `/www/luci-static/cream/bg/`，配置 `/etc/config/cream` 的 `main` 段
  - Rose → `/www/luci-static/cream-rose/bg/`，配置 `/etc/config/cream` 的 `rose` 段
- **上传**：jpg / jpeg / png / gif / webp，单张 1 KB – 8 MB。文件名、扩展名、大小和文件头都会校验，重名不覆盖；设置页里是哪一套就在哪一套的上传按钮传。
- **随机 / 固定**：默认每次刷新随机挑一张（登录页和后台共用同一套逻辑，图在服务端选好，首屏不闪白）；也可以在列表里把某张「设为固定」。
- **回退**：某一套图库为空时，该皮肤登录页与后台退回自己的渐变（Cream 淡蓝 / Rose 暖奶油），不会白屏。
- **升级注意**：1.3.5 及更早两套皮肤共用一个图库，升级到 1.3.6 后旧图仍归 Cream 使用，Rose 的图库是空的，需要单独上传（不会把蓝色调图自动复制给粉皮肤）。

不想装设置页也行：把图 `scp` 到上面任一目录后 `chmod 644` 即可，效果与上传一致。
建议 16:9、明亮通透的照片，单张控制在 200~400 KB；Rose 配暖调/粉调，Cream 配蓝调。

后台「系统 → 壁纸（Cream / Rose）」一页两块，标签会标出哪套是当前皮肤：

![wallpaper](docs/cream-bg-page.jpg)

Rose 皮肤下打开同一页，Rose 那块变成「当前皮肤」：

![wallpaper-rose](docs/cream-bg-page-rose.jpg)

有图时后台整页也会铺图，卡片仍是不透明白面，压在照片上的标题加了白色光晕：

![overview-bg](docs/cream-bg-overview.jpg)

Rose 皮肤铺自己那张图（暖粉渐变 + 粉调照片）：

![overview-bg-rose](docs/cream-bg-overview-rose.jpg)

## 目录结构

```
├── Makefile                              OpenWrt / luci.mk 打包入口
├── htdocs/luci-static/
│   ├── cream/
│   │   ├── cascade.css                   ← 生成物：bootstrap 基础样式 + 皮肤层
│   │   └── logo.svg
│   └── resources/menu-cream.js           侧栏菜单渲染器（图标 / 折叠 / 高亮）
│   └── resources/view/cream-bg.js        「系统 → 主题壁纸」设置页
├── ucode/luci/template/themes/cream/     → /usr/share/ucode/luci/template/themes/cream/
│   ├── header.ut                         侧栏 + 顶栏 + 内容容器 + 壁纸选图
│   ├── footer.ut
│   └── sysauth.ut                        登录页
├── root/                                 → 直接铺到根目录
│   ├── etc/uci-defaults/80_luci-theme-cream   注册主题、建图库目录、写 /etc/config/cream
│   └── usr/
│       ├── libexec/rpcd/luci.cream_bg   图库列表 / 上传落盘 / 删除
│       ├── share/rpcd/acl.d/luci-theme-cream.json
│       └── share/luci/menu.d/luci-theme-cream.json
├── src/
│   ├── cascade-base.css                  官方 bootstrap 样式表（Apache-2.0，仅作底座）
│   └── cream.css                         ★ 皮肤层，改配色就改这里
└── tools/build.py                        无 SDK 打包脚本
```

`cascade.css` 是 **`src/cascade-base.css` + `src/cream.css` 拼接**出来的。
拆成两段的原因：前半段保证所有 LuCI 页面功能正常（表单控件、表格、弹窗、状态组件），
后半段才是视觉改造 —— 这样升级 LuCI 时把 `cascade-base.css` 换个新版本即可，
皮肤层不用跟着重写。

> 生成物 `cascade.css` 是提交进仓库的，这样 `feeds install` 后不跑脚本也能直接编译。
> CI 会校验它与 `src/` 是否一致，不一致直接报错。

## 改配色

`src/cream.css` 顶部一组 CSS 变量就是全部配色：

```css
:root {
	--cr-bg: #f2f7fd;        /* 页面底色（淡蓝） */
	--cr-ink: #3c5165;       /* 主文字（冷灰蓝） */
	--cr-ink-2: #74899d;     /* 次要文字 */
	--cr-line-2: #cedeef;    /* 虚线 / 描边 */
	--cr-grad: linear-gradient(100deg, #5b8fd0 0%, #459fb8 100%);  /* 主渐变 */
	--cr-radius: 20px;       /* 卡片圆角 */
}
```

换成别的色系时，**只改变量会因为还有几十处散落的色值而花掉**（渐变阴影、输入框、
`emoji` 图标底色等都写死了）。1.0.6 的换色做法是把所有非语义色按 HSL 旋转色相到
204°–214°，语义色白名单跳过——照这个思路改最省事。

语义色（**不要动**）：`.label.success` 绿 `#4f8f74`、`.label.warning` 黄 `#97723a`、
`.label.danger` 红 `#af5f74`、`.cbi-button-reset` 粉红、`.cbi-input-invalid` 红。

改完 `python3 tools/build.py` 重新打包即可。调图标映射改 `menu-cream.js` 里的
`GROUP_ICONS` / `ITEM_ICONS`（键是路由名，不是显示标题，所以换语言也不影响）。

## 版本记录

| 版本 | 变更 |
| --- | --- |
| 1.3.9 | **修「刚登录时的概览还是旧版式，点一下菜单再回来才变新仪表盘」**：登录后第一屏落在 `/cgi-bin/luci/`（LuCI 根路径默认就是概览），而 `ov-dash.js` 之前只认 `/status/overview` 路径，直接提前退出；现在两种路径都识别，登录后首屏即渲染新仪表盘 |
| 1.3.8 | 修「升到 1.3.7 后浏览器里还是旧概览」：模板引用的 `cascade.css` / `ov-dash.js` 之前没有版本参数，浏览器按启发式缓存继续用旧的 CSS 或早先的 404 结果；现在都带上 `?v=1.3.8`（Cream 与 Rose 两套 header/footer 都改了），升级后刷新即生效 |
| 1.3.7 | **状态 → 概览仪表盘**：原生四张键值卡换成自建 `#ov-dash`（磁贴 + 双列键值表 + 三栏硬件/转发/服务卡 + 内存·存储·接口细分），每 5s 自行取数重绘（首轮 1.2s 补采一次让速率立刻出来）；取数走新增只读 rpcd 脚本 `luci.cream_ov`（CPU 主频/调频/指令集、hwmon+thermal、RAPL、conntrack、各网卡计数、上游网卡驱动/卸载/RSS、fw4/Flow Offloading/Packet Steering、服务运行状态），其余用 `luci` / `luci-rpc` / `network.interface` 现成接口，ACL 已补；旧卡用 `.ov-hide` 类隐藏（原生 5s 重绘会清掉内联样式）；自建卡片带可记忆的「隐藏 / 显示」按钮；Cream / Rose 共用 `cream/ov-dash.js`，Rose 的配色由 `tools/retint.py` 自动重映射 |
| 1.3.6 | Cream（淡蓝）与 Rose（暖粉）各自一套壁纸图库：「壁纸 · Cream」页分成两块，分别上传 / 删除 / 随机 / 固定，互不影响；Rose 用 `/www/luci-static/cream-rose/bg/` 与 `/etc/config/cream` 的 `rose` 段，rpcd 各方法新增 `skin` 参数（白名单 cream / rose）。升级时只补 `rose` 段、不复制旧图 |

| 1.3.5 | 图库为空时不再画表格（`colspan` 在部分皮肤布局下失效，提示会挤进「预览」列）；缩略图尺寸内联兜底，在 pulse 皮肤里打开本页也正常；菜单项改名为「壁纸（Cream / Rose）」，与 pulse 的「壁纸 · Pulse」区分 |
| 1.3.4 | 壁纸改成本机图库：登录页不再直连 `bing.biturl.top` / `api.dujin.org`（去掉外部请求），改由 `header.ut` 在服务端从 `/www/luci-static/cream/bg/` 随机选图，两套皮肤共用；新增「系统 → 主题壁纸」上传 / 删除 / 固定（rpcd `luci.cream_bg`，文件名/扩展名/大小/魔数全校验）；有图时后台整页也铺图。打包修正：apk 补 `root/usr`（此前 rpcd/菜单/ACL 没进包）、rpcd 脚本 0755、apk-tools 改固定版本 + sha256 校验、`WORK` 目录白名单、安装后 `rpcd reload`、ipk 去掉 `Provides: luci-theme` |
| 1.3.3 | favicon 与头像徽章随皮肤换色：`logo.svg` 改由 `tools/build.py` 按 `LOGO_COLORS` 生成（Rose 为 `#fbc9de → #ef93b6`），模板内联 SVG 中心圆点同步换色；之前 Rose 的 tab 图标仍是蓝色 |
| 1.3.2 | 两套配色统一提饱和：`Cream` 蓝青系饱和度 ×1.34（激活胶囊 `#3b86e2 → #2fa2c2`），`Rose` 饱和度系数提到 1.16、明度映射改为 `0.62l+0.32`（激活胶囊 `#f36185 → #e256a8`）；`retint.py` 增加深色文字保护（l ≤ 42% 转暖灰墨，标题不再发粉）与色值 clamp（修 7 位非法 hex 导致 logo 徽章透明） |
| 1.3.1 | `Rose` 粉色加重：色相偏移 +110°→+132°，饱和度系数 0.88→1.02 |
| 1.3.0 | 一个包内置两套主题：`Cream`（淡蓝）与 `Rose`（暖奶油 + 粉紫，复刻 1.0.5 配色）；两套共用模板与底座，`Rose` 由 `tools/retint.py` 自动从淡蓝皮肤重映射色相生成 |
| 1.2.5 | 全局字号再放大一档；登录框字号单独再放大一档（输入框 / 按钮 16px）；修复侧栏一级分组图标与文字上下错位（基础层 `.nav a { display:block }` 权重压掉了主题的 flex） |
| 1.2.4 | 全站字号 +1px（43 处），保持半像素档位 |
| 1.2.3 | 登录框底部 `LUCI · CREAM THEME` 改为指向本仓库的外链，hover 才高亮 |
| 1.2.2 | 竖栏再透一档（alpha .14/.26、blur 30px）；图标右侧显示系统名（读 `/proc/sys/kernel/hostname`）与其下方的 `theme-cream` 小字，整组居中 |
| 1.2.1 | 竖栏透明度下调、登录卡片整体上移，卡片与顶部距离改为 `clamp(2.25rem, 13vh, 7rem)` |
| 1.2.0 | 登录页改用 Bing 每日壁纸，左侧满高磨砂竖栏（26rem、距左 5%，对齐 argon 经典登录页），卡片保持本主题风格 |
| 1.1.0 | 侧栏图标改为「完整路径 → 节点名 → 标题关键字」三级匹配，不再出现空白项 |
| 1.0.9 | apk 升级路径补挂 `post-upgrade`，修升级后主题不注册 |
| 1.0.7 | 支持 OpenWrt 25.x 的 `.apk` 包 |
| 1.0.6 | 配色由「暖奶油 + 粉紫」改为「淡蓝冰感」 |
| 1.0.3 | ipk 改为官方 gzip+tar 三层结构，修模板路径少一层 `luci` |

## 排错

**apk 版装完提示 OK，但主题列表里没有 Cream、界面也没变** —— 有两个独立原因，
1.0.7 和 1.0.8 各踩了一个，1.0.9 一起修掉：

1. **1.0.7：脚本权限 0644。** 包内 `/etc/uci-defaults/80_luci-theme-cream` 被打成
   `0644`（apk 按文件系统权限入包，git 检出到 Windows 时 exec 位丢了），post-install
   里用 `[ -x ... ]` 判断，权限不够就静默跳过，末尾又是 `exit 0`，所以只看到一句 OK。
2. **1.0.8：升级不跑 post-install。** apk-tools 3 在**升级**（装过旧版再装新版）时
   只执行 `pre-upgrade` / `post-upgrade`，**不会**回落到 `post-install`；而 opkg 的
   `postinst` 是升级也会跑的，所以这条以前一直没暴露。只挂 `post-install` 的包，
   第二安装起就什么都不做。

1.0.9 起：`post-install` 与 `post-upgrade` 都挂上，打包脚本自检两者缺一即失败；
文件权限固定 `0755`，脚本改用 `sh` 显式调用不依赖 exec 位；装完还会回显一行
`luci.theme.Cream=...` 便于确认。

已经装了坏包的机器不用重装，跑一次就行：

```sh
chmod +x /etc/uci-defaults/80_luci-theme-cream
sh /etc/uci-defaults/80_luci-theme-cream
uci show luci | grep -i cream     # 应能看到 themes.Cream 和 mediaurlbase
rm -f /tmp/luci-indexcache*; /etc/init.d/uhttpd restart
```

浏览器 `Ctrl + F5`，主题列表里就有 Cream 了。


**侧栏有些菜单项前面没图标（只有一个小圆点）** —— 图标是按菜单节点名查表给的，
LuCI 各版本、各插件的节点名不统一（比如 25.x 的软件包叫 `package_manager`、
保守式升级叫 `at_sysupgrade`、第三方代理叫 `daed` / `openclash`），查不到就退化成
一个点。1.1.0 起改成三级匹配：先按完整路径（`status/firewall`）、再按节点名、
最后按标题关键字兜底，实在认不出来就用所属分组的图标，不会再出现空白项。

**页面还是 bootstrap 样式，右上角有个 `THEME FALLBACK` 徽章** —— 点它能看到具体报错。
最常见的是模板路径不对：LuCI 只会在 `/usr/share/ucode/luci/template/themes/<主题名>/`
下找 `header.ut`，少一层 `luci` 就会整个回退。装完可以用这两条确认：

```sh
ls /usr/share/ucode/luci/template/themes/cream/     # 应有 header.ut footer.ut sysauth.ut
uci get luci.main.mediaurlbase                      # 应为 /luci-static/cream
```

**改了配置没反应** —— 清缓存：

```sh
rm -f /tmp/luci-indexcache* ; /etc/init.d/uhttpd restart
```

浏览器再 `Ctrl + F5`。

## 已知取舍

- 侧栏图标用系统 emoji，包体小、加载快，代价是不同系统下画风略有差异；
  想要统一的线性图标得再塞一套 SVG sprite。
- 只做浅色。参考风格本身就是浅调，系统深色偏好会被忽略（header 不写
  `data-darkmode`）。

## 维护者

seayang888 · [github.com/seayang888](https://github.com/seayang888) · sniumail@gmail.com

## 致谢与许可

- 布局、JS 运行逻辑与基础样式来自 [openwrt/luci](https://github.com/openwrt/luci) 的
  `luci-theme-bootstrap`，遵循 Apache License 2.0
- 本仓库的皮肤层、菜单渲染器、打包脚本同样以 **Apache-2.0** 发布，见 [LICENSE](LICENSE)
- 非 OpenWrt 官方项目，属第三方主题；据 Apache-2.0 要求，分发时请保留出处说明