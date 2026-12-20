# 提交主题

1. 复制 themes/mint-arcade 到 themes/<id>。id 使用小写英文字母开头，仅含小写字母、数字和连字符，最多 48 字符，避开内置主题名。
2. 将入口改名为 <id>.json。主题的 name 与 manifest.json 中的 name 保持一致。
   图片、字体、声音均放在同级的 <id>/ 内，引用如 <id>/background.png。
   Theme Studio 导出包解压后请同步修改引用。单主题文件总量最多 64 MiB。
3. 更新 manifest.json 中的 id、entry、name、description、author、license、version 和 type。
   entry 必须为 <id>.json。包含 screens 的主题使用 layout，配色主题使用 color。
   version 和可选 min_os_version 采用三段数字，例如 1.2.0。发布内容变动时必须递增 version，
   否则已安装设备不会更新。只提交有权分发且符合声明许可的素材。
4. 执行 python scripts/build.py。入口允许 // 与块注释，manifest 使用严格 JSON。
   构建检查基本结构和静态 src、fallback 路径，表达式、字体、声音及渲染效果请在 Theme Studio 和设备上另行检查。
5. 提交 PR，附首页、游戏库上下屏截图、测试的系统版本和素材来源。维护者审核版本递增、版权及设备表现。
   manifest.json 不进入安装包。
