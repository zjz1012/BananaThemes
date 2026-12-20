# Banana Themes

BananaOS 配色与布局主题仓库。Python 3.11+，仅使用标准库。

## 本地运行

```sh
python -m unittest discover -s tests
python scripts/build.py
python -m http.server 8808 --bind 127.0.0.1 --directory dist
```

打开 http://127.0.0.1:8808/ 搜索主题、查看配色、下载 ZIP。解压到卡上的
`banana/themes/`，入口必须是 `banana/themes/<id>.json`。先备份同名文件。
本地基础构建仅显示色板。线上版可切换首页与游戏库，点击双屏截图放大。

另开终端模拟设备检查更新，下载到当前目录，不覆盖已有文件。

```sh
python scripts/fetch.py http://127.0.0.1:8808/index.json banana-dusk --installed 0.9.0 --os-version 1.0.0
```

## 发布

GitHub 仓库 Settings → Pages → Source 选择 GitHub Actions。PR 运行测试和构建，
main 推送或手动运行工作流后将整个 dist 发布到 Pages。使用干净的构建目录，
本地重复构建不会清理旧 ZIP。线上只发布当前版本，旧包地址不保证保留。
索引地址为站点根路径下的 index.json。使用可信 HTTPS 源。

## 设备端约定

- schema_version 为整数 1。未知版本停止处理。themes 为数组，以 id 标识主题。
- 每条包含 manifest 的必填字段，可选 min_os_version，以及 palette 色板、
  download 相对路径、size 字节数、sha256 小写十六进制摘要。
- 相对索引 URL 解析 download。按三段整数比较版本，仅更新更高版本。
  若指定最低系统版本且系统版本未知，跳过。安装记录应按来源和 id 区分。
- 下载后核对长度和摘要。摘要无法验证索引发布者身份。当前没有签名。
  下载示例不解压或写卡。设备集成时还需限制解压体积、路径、符号链接，
  保护用户文件，验证渲染并在失败时恢复备份。

[主题投稿说明](CONTRIBUTING.md) · [BananaOS 主题规范](https://github.com/zjz1012/BananaLinux/blob/main/docs/THEMES.md)

## 双屏预览与编辑器

在 Linux 按 .github/workflows/catalog.yml 固定的提交检出 BananaLinux 到 engine 并安装依赖，然后执行

```sh
make -C engine/ui host -j4
python scripts/render.py engine studio-zh
```

索引可选字段 studio 指向编辑器。主题 preview 为相对路径前缀，追加 home-top.png、home-bot.png、lib-top.png 或 lib-bot.png。截图使用示例库，未经真机验证。

在线编辑需通过 HTTPS 或 localhost 访问。卡片导入校验 ZIP，不覆盖此前草稿，请用 Export 保存。Studio 的实时预览仅支持布局。
顶部直达[中文主题编辑器](https://zjz1012.github.io/BananaLinux/theme-studio/?lang=zh-Hans)。主题卡使用[汉化版源码](https://github.com/zjz1012/BananaLinux/tree/a3f1df69e73b3d57e5cdc14c417ae5170005589b/tools/theme-studio)加上自动导入逻辑，构建前将该提交检出到 studio-zh。原生渲染器来自 [BananaLinux](https://github.com/zjz1012/BananaLinux/tree/b1ca1ff3c7d2c64880057feb0955800cf553dd7d)，上游 MIT 许可发布于 studio/LICENSE.txt。

## BananaLinux 原版主题

本仓库收录 [BananaLinux 0.8.1 的系统主题](https://github.com/zjz1012/BananaLinux/tree/b1ca1ff3c7d2c64880057feb0955800cf553dd7d/system/rootfs/usr/share/banana/themes) 19 款和 [文档示例](https://github.com/zjz1012/BananaLinux/tree/b1ca1ff3c7d2c64880057feb0955800cf553dd7d/docs/themes) 3 款。10 款 Studio 预设已经包含在系统主题中。原作者和主题名称保留，文件名以 bl- 开头，避免替换内置文件。如果卡上已有同名内置主题，菜单可能出现同名项。1.0.0 是本仓库首次打包的版本。

每个包的资源目录含 NOTICE.txt，注明来源和授权。Glass 的部分图标使用 CC0，Plaza 的部分图标使用 CC BY 4.0，Nunito 使用 OFL 1.1，具体归属见包内说明。这些上游内容适用各自的许可。scripts/import_banana.py 是首次导入脚本，需在尚未创建 bl- 目录时使用。
