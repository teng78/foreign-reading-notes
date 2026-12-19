# Deixis 0.1.1 核对记录

## 来源与版本

- 仓库：`https://github.com/inspiros/typst-deixis`
- 本地参考目录：`.reference-src/typst-deixis`
- 核对提交：`a936d93f2c06b5c92867740dbfcea733343c8510`
- tag：`v0.1.1`
- `typst.toml`：package `deixis` 0.1.1，compiler `0.14.0`
- LICENSE：MIT
- 正式依赖：`#import "@preview/deixis:0.1.1": *`

## 实现机制

Deixis 将 mark 与 note body 解耦，通过内部 ID 配对。inline mark 和 region mark 把 metadata 写入文档；`query` 与 location 获取最终页码和坐标；page foreground/background 负责叠加高亮、连接线和页边批注。margin layout 在左右边距内根据 mark 坐标、间距、对齐严格度和 spillover 设置进行碰撞规避。routing 模块根据起止端口生成 straight、right-angle、chamfer、curve、U/CCR 路径，并可在两端画箭头。region mark 使用命名 pin 的包围盒，适合跨内容块高亮。

## Windows 实测

- Typst 0.15.1 成功编译 `examples/showcase.typ`（2 页）。
- Typst 0.15.1 成功编译 `examples/margin-note.typ`（1 页）。
- Poppler 24.04.0 成功将官方示例渲染为 PNG，中文路径可用。
- 首次 Universe 包下载在 C:/D: 跨盘移动时失败；设置同盘 `TYPST_PACKAGE_CACHE_PATH` 后成功。项目渲染器已内置该环境设置。

## 复用与扩展边界

官方包负责精确定位、高亮、左右边注、自动避让、连接曲线和箭头。`templates/extensions.typ` 只补充参考样例需要的纸张背景、配色、手写感容器与总结框，不重复实现 Deixis 布局引擎。

Deixis 的页边批注无法主动创建新页。Typst 根据实际高度分页，批注可以顺延到已有的下一页。只有显式设置 `page_break_before` 时，`scripts/frnlib/layout.py` 才会把正文分段分页。
