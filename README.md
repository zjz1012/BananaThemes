# Banana Themes

[**浏览主题商店**](https://zjz1012.github.io/BananaThemes/) · [中文主题编辑器](https://zjz1012.github.io/BananaLinux/theme-studio/?lang=zh-Hans) · [投稿指南](CONTRIBUTING.md) · [系统主题源](https://zjz1012.github.io/BananaThemes/index.json)

BananaOS 双屏掌机主题库，现有 **18 款布局主题**和 **6 款配色主题**。想换菜单样式、调整上下屏内容，选「布局」。想保留默认操作和排版，只换颜色或壁纸，选「配色」。

## 双屏预览

| Vinyl Lounge · 黑胶唱片 | Plaza light · 彩色磁贴 | Hillside · 复古桌面 |
| :---: | :---: | :---: |
| ![Vinyl Lounge 首页上屏](https://zjz1012.github.io/BananaThemes/shots/bl-vinyl-lounge-home-top.png) | ![Plaza light 首页上屏](https://zjz1012.github.io/BananaThemes/shots/bl-plaza-light-home-top.png) | ![Hillside 首页上屏](https://zjz1012.github.io/BananaThemes/shots/bl-hillside-home-top.png) |
| ![Vinyl Lounge 首页下屏](https://zjz1012.github.io/BananaThemes/shots/bl-vinyl-lounge-home-bot.png) | ![Plaza light 首页下屏](https://zjz1012.github.io/BananaThemes/shots/bl-plaza-light-home-bot.png) | ![Hillside 首页下屏](https://zjz1012.github.io/BananaThemes/shots/bl-hillside-home-bot.png) |

截图由 BananaOS 原生界面程序使用示例游戏库生成，未经掌机实测。进入[主题商店](https://zjz1012.github.io/BananaThemes/)可以切换「首页」和「游戏库」，点击双屏截图即可放大。

## 安装到掌机

1. 在商店选择主题，点击「下载 ZIP」。如果主下载中断，可点「备用下载」从 GitHub Releases 获取同一份 ZIP。
2. 将 ZIP **直接解压到存储卡的 `banana/themes/`**。如果已有同名文件或文件夹，先备份。
3. 在掌机的「设置 → 外观与声音 → 主题」中选择刚安装的主题。

以 Plaza light 为例，入口 JSON 与资源文件夹应当并排放置。

```text
banana/
└── themes/
    ├── bl-plaza-light.json
    └── bl-plaza-light/
        ├── fonts/
        ├── icons/
        └── …
```

**找不到主题？** 检查解压时是否多套了一层文件夹。入口 JSON 必须直接位于 `banana/themes/`。纯配色主题可能只有一个 JSON 文件。

**出现两个同名主题？** 从 BananaLinux 收录的主题保留原名，安装文件加了 `bl-` 前缀。掌机已内置同款主题时，菜单中可能同时显示两份。

## 编辑与投稿

- **修改现有主题**　在主题卡上点击「用中文编辑器打开」，编辑器会校验并载入主题包和资源。此入口保留原有草稿，当前修改不会自动保存，请在离开前点击「导出」。
- **从头制作**　打开[中文主题编辑器](https://zjz1012.github.io/BananaLinux/theme-studio/?lang=zh-Hans)，从模板开始。编辑器的实时预览仅支持布局主题。
- **分享作品**　参考[配色示例](themes/mint-arcade)、[布局示例](themes/bl-hillside)和 [BananaOS 主题规范](https://github.com/zjz1012/BananaLinux/blob/main/docs/THEMES.md)，按[投稿指南](CONTRIBUTING.md)提交 Pull Request。

## 开发与系统接入

[主题索引 index.json](https://zjz1012.github.io/BananaThemes/index.json) 提供版本、兼容性、下载路径、文件大小和 SHA-256。仓库提供检查更新和下载的参考脚本，当前安装方式为手动解压。

<details>
<summary>本地构建、测试与发布</summary>

基础构建需要 Python 3.11 或更高版本，仅使用标准库。在仓库根目录运行以下命令。

```sh
python -m unittest discover -s tests
python scripts/build.py
python -m http.server 8808 --bind 127.0.0.1 --directory dist
```

访问 [本地商店](http://127.0.0.1:8808/) 查看色板和下载包。另开终端可模拟版本检查，脚本将 ZIP 保存到当前目录，不覆盖已有文件。

```sh
python scripts/fetch.py http://127.0.0.1:8808/index.json banana-dusk --installed 0.9.0 --os-version 1.0.0
```

完整构建需在 Linux 上按[发布工作流](.github/workflows/catalog.yml)安装依赖，将指定版本的 [BananaLinux](https://github.com/zjz1012/BananaLinux/tree/b1ca1ff3c7d2c64880057feb0955800cf553dd7d) 和[中文编辑器源码](https://github.com/zjz1012/BananaLinux/tree/a3f1df69e73b3d57e5cdc14c417ae5170005589b/tools/theme-studio) 分别检出到 `engine/` 和 `studio-zh/`，再生成截图和带导入功能的编辑器。

```sh
make -C engine/ui host -j4
python scripts/render.py engine studio-zh
```

使用 HTTPS 或 localhost 测试编辑器导入。GitHub Pages 的发布源选择 GitHub Actions。PR 触发测试和构建，推送到 main 或在 main 手动运行工作流后发布 `dist/`。首次在自己的仓库部署前，请先创建名为 `packages-v1` 的公开 Release。发布流程只追加新文件，并校验归档摘要、恢复历史下载路径。发布时使用干净目录，本地重复构建不会清理旧 ZIP。

</details>

<details>
<summary>主题源协议与更新校验</summary>

- 仅处理 `schema_version` 为整数 `1` 的索引。`themes` 数组中的每一项包含清单必填字段，安装记录按来源和 `id` 区分。
- 将 `version` 按三段整数比较，只更新到更高版本。若声明了 `min_os_version`，系统版本未知或低于要求时跳过。
- 以索引 URL 为基准解析 `download`。索引只列当前版本。[历史 ZIP](https://github.com/zjz1012/BananaThemes/releases/tag/packages-v1) 同时保留在 Pages 原路径和 Releases，供断点续传。
- 可选字段 `mirrors` 是备用 ZIP 的绝对 HTTPS 地址数组。优先使用 `download`，失败后按顺序尝试备用地址，允许 GitHub 下载重定向。仅对相同 SHA-256 的包复用断点，收到完整响应时应从头写入。旧客户端可忽略该字段。
- 使用可信 HTTPS 源，下载后核对 `size` 字节数和 `sha256` 小写十六进制摘要。当前索引未签名，摘要无法验证发布者身份。
- `palette` 提供色板。可选的 `preview` 是截图路径前缀，追加 `home-top.png`、`home-bot.png`、`lib-top.png` 或 `lib-bot.png`。索引顶层的 `studio` 和 `studioVersion` 分别提供编辑器路径和缓存版本。
- 参考脚本不解压或写卡。设备端安装需限制解压体积、检查路径和符号链接、保护用户文件，并在渲染失败时恢复备份。

</details>

## 来源与许可

本仓库包含 Banana Dusk、Mint Arcade，以及 BananaLinux 0.8.1 的 [19 款系统主题](https://github.com/zjz1012/BananaLinux/tree/b1ca1ff3c7d2c64880057feb0955800cf553dd7d/system/rootfs/usr/share/banana/themes)和 [3 款文档示例](https://github.com/zjz1012/BananaLinux/tree/b1ca1ff3c7d2c64880057feb0955800cf553dd7d/docs/themes)。10 款 Studio 预设已计入系统主题。收录主题的 `1.0.0` 表示本仓库首次打包版本。

仓库代码采用 [MIT 许可](LICENSE)。收录主题保留原作者署名，具体授权见各包资源目录中的 `NOTICE.txt`。Glass 部分图标采用 CC0，Plaza 部分图标采用 CC BY 4.0，Nunito 字体采用 OFL 1.1。编辑器的[上游许可证](https://zjz1012.github.io/BananaThemes/studio/LICENSE.txt)随站点发布。
