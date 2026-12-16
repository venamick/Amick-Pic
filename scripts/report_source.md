# 执行摘要

## 结论

**产品方向成立，定位调整为“开源免费 + 光栅/矢量通吃 + 性能优先 + 专利/版权由构建者选择”。**

- **性能与功能实现优先**。打开快、批量快、矢量清晰、内存可控是 v1.0 主目标；许可证/专利只影响 codec 是否编译，不改变热路径设计。
- **Qt 6.8 LTS 是唯一基线**（不支持 Qt5）。Qt6 有官方二进制、macOS ARM 原生支持、`QImageReader::setAllocationLimit` 和更完整的 SVG 能力；M0 已按 Qt6-only 验证。
- **开源免费，采用 GPLv3 + CLA**。承诺**已发布开源版本不收回**；新版本可以增加闭源功能/模块；默认 core 不放 GPL/AGPL。
- **“任意格式”改为“光栅↔光栅、矢量→光栅”的矩阵**。v1.0 支持 13 类光栅读 + SVG 矢量读，11 类光栅写；不做光栅→矢量。
- **专利/版权格式“代码支持、构建时选择”**。`standard` 默认关闭高风险格式；`full`/`custom` 通过 `AMICKPIC_ENABLE_*`/`AMICKPIC_ENABLE_ALL_CODECS` 开启，UI 标记；编译开关不等于许可。
- **最大风险不是 GUI，而是性能目标、矢量渲染保真、元数据/ICC、三平台分发。** 签名/公证当前延期。
- **M0-M5 状态**：M0 Windows/Qt6 验证；M1-M3 功能基线；M4 Windows standard portable ZIP + Inno Setup 安装器（无签名 + SHA-256）；M5 发布检查、SBOM/第三方 notices、release notes 与最终包校验通过。**`full` 不随官方二进制分发**；macOS/Linux CI 配置保留但不执行；参考性能/团队等按负责人决定移除。

## 三个关键判断

| 判断 | 说明 | 建议 |
|---|---|---|
| 开源许可 | 历史版本不收回；新版本可加闭源功能 | **GPLv3 + CLA（已决定）** |
| Qt 版本 | Qt5 已 EOL；Qt6 官方二进制/ARM/解码限制 API 更合适 | **Qt 6.8 LTS**；不支持 Qt5 |
| 专利/版权格式 | 代码可支持；是否编译由构建者选择 | **`standard` 默认关闭；`full`/`custom` 可开**；构建者确认许可 |

## 关键数字

| 项目 | 建议目标 |
|---|---|
| v1.0 周期 | 15–17 周（1 名资深 Qt/C++ + 0.5 设计 + 0.5 QA + 0.2 DevOps） |
| 工作量 | 约 30–35 人周（含 20% 缓冲） |
| 支持平台 | Windows 10 21H2+/11 x64；macOS 12+（arm64+x86_64）；Linux x86_64（glibc ≥ 2.31） |
| v1.0 读格式 | 13 类光栅 + SVG/SVGZ 矢量 |
| v1.0 写格式 | 11 类光栅（JPEG/PNG/BMP/WebP/TIFF/ICO/Netpbm/XBM/XPM/WBMP/ICNS） |
| 专利/版权格式 | HEIC/HEIF（高）、AVIF（低/待确认）、JXL/JP2（低/可选）；`standard` 默认不含 HEIC |
| 安装包估算 | Windows 30–60 MB；macOS DMG 40–70 MB；Linux AppImage 60–90 MB |
| 性能目标 | 24MP 预览 ≤400ms 目标/500ms 门槛；100 张 12MP→WebP ≤50s 目标/60s 门槛；SVG 1024px ≤200ms 目标/300ms 门槛 |
| 质量门槛 | P0/P1=0；转换成功率 ≥99.9%；无已知 Critical CVE |

## 已关闭与仍待确认

**已关闭：**

1. **最终许可证**：GPLv3 + CLA（GPL-3.0-only）；见 LICENSE/CLA。
2. **历史版本承诺**：已写入 README：“历史开源版本不收回、新版本可加闭源功能”。
3. **构建预设**：采用 M0 设定：`standard` AVIF on/高风险 off；`full` 全部 on + GPL；`custom` 逐项。
4. **SVG 后端**：v1.0 默认 QtSvg + sanitizer；resvg/librsvg 作为后续可选。
5. **GPL 开关**：`AMICKPIC_ALLOW_GPL_DEPS` 为正式开关，仅进 full/custom。
6. **签名**：当前暂不签名，无签名发布 + SHA-256；签名/公证延期。
7. **仓库治理**：LICENSE/CLA/CONTRIBUTING/GOVERNANCE/SECURITY/CoC/Issue/PR 模板已创建。
8. **`full` 分发**：`full` 不随官方二进制分发；官方只发布 `standard`；`full`/`custom` 仅源码/开发者构建。

**按负责人决定移除的阻塞项：**

- macOS/Linux CI 配置保留，但不执行、不跑测试；
- 参考硬件性能/GUI/启动/取消/soak、团队与工期、完整测试自动化不再阻塞；
- CLA 法务审阅/商业/双许可路径不在当前功能编码阻塞项内。

**M1 已实现**：Qt Widgets 查看/单张转换、`formats`/`probe`/`convert` CLI、SVG 安全、严格 JPEG、AVIF（standard）、HEIC/JXL/RAW/EXR（full）、QtTest 基础测试；详见 `docs/17-M1功能实现说明.md`。

# 1 产品与范围

## 1.1 产品定位

Amick Pic 是一款**开源免费、离线、轻量、跨平台**的图片查看与格式转换桌面工具：

- **看**：光栅图片 + SVG 矢量图；缩放/平移/动画/TIFF 多页/EXIF/ICC。
- **转**：光栅→光栅；矢量→光栅（按指定像素/DPI）；不做光栅→矢量。
- **批**：队列、进度、取消、失败重试、转换报告；CLI 可脚本化。
- **合规**：专利风险格式代码支持、默认关闭、UI 标记、构建配置可审计。
- **不做**：图层编辑、画笔、AI 修图、云相册、视频编辑、光栅→矢量。

## 1.2 用户与场景

| 画像 | 关键诉求 | 主要痛点 |
|---|---|---|
| 普通用户 | 一键转 JPG/PNG；体积小；不上传 | 选项太多；怕转坏；怕隐私泄露 |
| 摄影爱好者 | 批量、保留 EXIF/ICC、长边限制 | 转完丢拍摄信息；颜色偏；批量慢 |
| 设计师/运营 | SVG/Logo 转多尺寸 PNG；透明；批量 | 矢量转码模糊；命名乱；重复劳动 |
| 开发者/运维 | CLI、退出码、JSON、可复现 | GUI 无法自动化；ImageMagick 参数复杂 |
| 企业/开源用户 | 离线、合规、可审计、可自行构建 | 许可证/专利不清；无法确认构建开关 |

核心故事：

- 普通用户把 HEIC 拖进来（若使用 `full` 构建），一键转 JPG，方向正确。
- 运营把 200 张 WebP 批量转 PNG，长边 1920，有进度/取消/报告。
- 设计师把 SVG Logo 批量转 1024px PNG，透明保留、边缘清晰。
- 开发者在 CI 中把 `assets/*.svg` 转 PNG，失败退出码非 0。
- 发行者能查看 `full`/`custom` 构建启用了哪些 codec，并自行确认许可。

## 1.3 做 / 不做

**v1.0 做**：光栅/矢量查看；单张/批量转换；SVG 栅格化；队列/取消/重试/报告；基础 CLI；三平台安装包；中英文/深浅色/高 DPI；`standard`/`full`/`custom` 构建预设；性能基准。

**v1.0 不做**：图层/蒙版/画笔/滤镜；AI；视频/PDF 编辑/PSD 图层；云同步/账号；移动端/Web；任意第三方插件；光栅→矢量；HEIC 编码默认分发；GIF 动图写；TIFF 多页写；ICO 多尺寸写；32 位/Win7。

## 1.4 功能需求摘要

| 域 | 关键需求 | 优先级 |
|---|---|---|
| 打开/导入 | 文件/拖放/文件夹/递归/剪贴板/最近/命令行/内容识别/损坏处理 | M |
| 查看/导航 | 适应/1:1/缩放/平移/旋转/动画/多页/缩略图/深色/大图降采样 | M |
| 矢量 | SVG/SVGZ 查看、缩放重渲染、viewBox、安全限制、目标像素栅格化 | M |
| 信息/元数据 | 基本信息、EXIF、ICC、XMP/IPTC、隐私清理 | M/S |
| 转换 | 单张/批量、格式/质量/尺寸/ICC/元数据/透明/命名/冲突/预设/校验/重试 | M |
| 队列 | 任务列表、进度/ETA、取消/暂停、并发、失败、CSV/JSON 报告 | M |
| CLI | convert/probe/formats/presets、JSON、退出码、dry-run、矢量尺寸 | M/S |
| 构建/许可 | standard/full/custom、编译开关、能力表、UI 标记、SBOM | M |
| 系统 | 设置/中英文/主题/文件关联/便携/日志/关于/高 DPI/Unicode | M/S |

## 1.5 非功能需求摘要

| 类别 | 关键指标 |
|---|---|
| 性能 | 冷启动 ≤1.2/1.5s；24MP 预览 ≤400/500ms；100×12MP→WebP ≤50/60s；SVG 1024px ≤200/300ms；取消 ≤300/500ms（目标/门槛） |
| 可靠 | 转换成功率 ≥99.9%；无静默损坏；原子写；8h soak；部分失败不影响其余 |
| 兼容 | Win10 21H2+/11 x64；macOS 12+ arm64/x86_64；Linux glibc 2.31+ X11/Wayland |
| 安全 | 默认无网络；像素/尺寸限制；SVG 禁脚本/实体/外部资源；codec 白名单；fuzz |
| 易用/无障碍 | 3 分钟首次转换；键盘全流程；WCAG 2.1 AA；中英双语；150% 字体 |
| 许可证 | core 无 GPL；GPLv3+CLA；Qt LGPL 合规；SBOM/notices |
| 专利/版权 | `standard` 默认关闭高风险 codec；`full`/`custom` 可开；UI/CLI 标记 |
| 体积 | Windows ≤60MB（目标 45）；macOS DMG ≤70MB；AppImage ≤90MB |

## 1.6 验收标准

- 所有 M 需求通过；光栅/矢量矩阵 v1.0 通过。
- SVG 查看缩放清晰；SVG→PNG 1024px 尺寸/透明正确；不提供光栅→矢量。
- 批量 100 张混合格式：统计准确、报告可打开、失败可重试。
- CLI 退出码/JSON/dry-run/矢量尺寸与 GUI 一致；`formats --json` 标记专利风险。
- `standard` 默认不含 HEIC/HEVC 入口；`full`/`custom` 构建配置/SBOM 可查。
- P0/P1=0；测试通过率 ≥98%；性能关键项达标；三平台无签名发布可安装/可校验（签名/公证延期）。
- SBOM/notices 完整；Qt LGPL 合规清单完成；CLA 记录完整。

## 1.7 版本规划

| 版本 | 范围 | 目标 |
|---|---|---|
| v1.0 MVP | 光栅/矢量查看 + 转换 + 队列 + 基础 CLI + 三平台 + 专利开关 | 可用、稳定、可评审 |
| v1.1 | 高保真 SVG（resvg/librsvg）、GIF 动图写、APNG、ICO 多尺寸、TIFF 多页、队列恢复 | 补齐高频输出/矢量保真 |
| v1.2 | HEIC 只读（构建选项）、AVIF/JXL 完善、RAW、PDF 首页导入（候选） | 覆盖新格式 |
| v1.3 | 裁剪/水印/边框、watch folder、Shell 集成 | 提升工作流 |
| v2.0 | 签名插件 SDK、自动更新、企业策略、脚本化导出 | 生态与可持续 |

> v1.x 候选功能保留，不因 v1.0 砍掉而删除。

# 2 技术方案

## 2.1 总体架构

```text
┌─────────────────────────────────────────────────────────────┐
│ 表现层：amickpic_ui (Qt Widgets)  │  amickpic_cli (无 Widgets) │
└───────────────┬───────────────────────────────┬─────────────┘
                │                               │
┌───────────────▼───────────────────────────────▼─────────────┐
│ 应用服务：文档/队列/预设/设置/报告 + FeatureRegistry        │
└───────────────────────────────┬─────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────┐
│ 领域/引擎：ImageDocument / VectorDocument / Pipeline         │
│           Metadata / Color / Transform / PixelBudget         │
└───────────────────────────────┬─────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────┐
│ 输入/渲染：CodecRegistry (Qt/原生) + VectorRegistry (QtSvg)  │
└───────────────────────────────┬─────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────┐
│ 平台：QSettings / 日志 / 文件关联 / 单实例 / Win/Cocoa/XDG   │
└─────────────────────────────────────────────────────────────┘
```

**依赖规则**：`core` 不依赖 UI/CLI；UI/CLI 共享引擎；引擎依赖 codec/vector 接口；第三方库只在模块层；`FeatureRegistry` 是“能不能用”的唯一入口。

## 2.2 模块划分

| 模块 | 职责 |
|---|---|
| core | 错误码、Result、图像/矢量模型、元数据、色彩、变换、命名 |
| codecs | 光栅格式注册、探测、解码、编码；专利风险元数据 |
| vector | SVG 解析/渲染、后端选择、安全限制 |
| features | 构建配置、codec 可用性、专利风险、原因 |
| engine | 转换请求、流水线、任务、队列、报告、预设 |
| platform | 设置、路径、日志、文件关联、单实例 |
| ui | 主窗口、光栅/矢量查看器、批量、设置 |
| cli | 参数解析、退出码、报告、能力查询 |

## 2.3 转换流水线

```text
Queued → Probing → Decoding (Raster) / Rendering (Vector)
       → Transforming → Encoding → Finalizing
                                    ├→ Succeeded
                                    ├→ Failed
                                    └→ Cancelled
```

- **Probing**：光栅读头部；矢量读 viewBox/固有尺寸；执行像素/安全预算。
- **Decoding**：光栅解码，应用 EXIF 方向；必要时缩放解码。
- **Rendering**：矢量按目标像素/DPI 直接渲染；不先小图再放大。
- **Transforming**：尺寸/旋转/背景/色彩；Alpha 预乘；默认不放大（光栅）。
- **Encoding**：按格式能力写临时文件；只暴露 codec 实际支持的参数。
- **Finalizing**：元数据/ICC、flush、原子替换、重新打开校验。

## 2.4 线程模型

- UI 主线程只做窗口/模型/QPixmap；解码/矢量渲染/编码/扫描在 worker。
- `JobScheduler` + `QThreadPool`，默认并发 `min(4, CPU-1)`。
- `QSvgRenderer` 不跨线程共享；每个 worker 独立创建。
- `QImage` 可跨线程按值传递；`QPixmap` 只在 UI 线程。
- 进度节流 10Hz；批量 4Hz；取消在阶段边界/行级检查。

## 2.5 编解码/矢量策略

| 格式 | v1.0 实现 | 构建/风险 |
|---|---|---|
| JPEG/PNG/BMP | Qt 内置 | None |
| GIF | Qt 读 | None；写 P1 |
| WebP | Qt imageformats | None/Low；动画读、静态写 |
| TIFF | Qt imageformats | 多页读、单页写 |
| ICO | Qt qico | 多尺寸读、单尺寸写 |
| TGA | Qt | 只读 |
| **SVG/SVGZ** | **QtSvg QSvgRenderer** | 格式无专利；resvg/librsvg 可选 |
| HEIC/HEIF | libheif+libde265 | **High；默认 OFF** |
| HEIC 写 | Kvazaar/商业 HEVC | **High；默认 OFF + 许可** |
| AVIF/JXL/JP2/RAW/EXR | 原生库 | Low/Medium；默认按矩阵 |

**为什么让 UI 不直接调用 QImageReader/QSvgRenderer**：统一错误映射、像素预算、能力/专利门控、元数据策略；否则两套逻辑难测试。

## 2.6 元数据与色彩

- **元数据策略**：PreserveSafe（默认）/ PreserveAll / CopyrightOnly / PrivacyClean / Strip。
- **读取**：libexif + XMP SDK（P1）+ 格式原生。
- **写入**：按目标格式能力；不支持则 warning + 报告，不阻断。
- **方向**：解码时 `setAutoTransform(true)`，写回 Orientation=1。
- **色彩**：QColorSpace + lcms2；默认 sRGB 8-bit；目标不支持 ICC 时转换并提示。
- **透明**：目标不支持 Alpha 时按背景色合成，默认白。

## 2.7 大图/大 SVG 与内存

- 默认像素上限 100MP，可调 500MP；解码/渲染前检查头部/尺寸。
- Qt6 用 `QImageReader::setAllocationLimit` + 应用层 PixelBudget。
- 光栅预览用 `setScaledSize`；矢量按目标像素直接渲染。
- SVG：禁“先渲染巨大尺寸再缩小”；限制元素数/解压比/渲染像素。
- 64 位；500MP RGBA 约 2GB，必须显式警告。

## 2.8 平台部署

| 平台 | 构建 | 打包 | 签名 |
|---|---|---|---|
| Windows | MSVC 2019/2022 x64，Qt 6.8 | windeployqt + Inno Setup | **暂不签名**；未来 Authenticode |
| macOS | Xcode 15+，universal2 | macdeployqt + DMG | **暂不签名/公证**；未来 Developer ID + notarytool + staple |
| Linux | GCC 9+，glibc 2.31 基线 | linuxdeploy + AppImage | SHA-256（可选 GPG） |

# 3 技术选型与许可证

## 3.1 Qt5 vs Qt6（历史比较，Qt5 不支持）

| 维度 | Qt 6.8 LTS | Qt 5.15.19 |
|---|---|---|
| 支持状态 | 支持中 | 已 EOL |
| 官方二进制 | 有 | 旧版 5.15.2 为主 |
| macOS ARM | 原生 | 需自建/验证 |
| 解码内存 API | `setAllocationLimit` | 无公开 API |
| SVG | 1.2 Tiny + 扩展 | 1.2 Tiny |
| 长期风险 | 低–中 | 高 |

**建议**：Qt 6.8 LTS 唯一基线；不支持 Qt5。

## 3.2 关键依赖许可证

| 组件 | 许可证 | 用途 | 进入 core |
|---|---|---|---|
| Qt 6.8 | LGPLv3/GPLv3/商业 | GUI/图像/SVG | 是（动态） |
| libjpeg-turbo/libpng/libtiff/libwebp | BSD/libpng/libtiff/BSD | 光栅 codec | 是 |
| libexif | LGPL-2.1 | EXIF | 是（动态） |
| lcms2 | MIT | ICC | 是 |
| Adobe XMP SDK | BSD-3 | XMP | 是 |
| libheif/libde265 | LGPL-3 | HEIC 只读 | 可选（构建选项） |
| libavif/dav1d | BSD-2 | AVIF | 可选 |
| LibRaw | LGPL-2.1/CDDL | RAW | 可选 |
| resvg | MPL-2.0 | SVG 高保真 | 可选 |
| librsvg | LGPL-2.1+ | SVG 高保真 | 可选 |
| Exiv2 | GPL-2+ / 商业 | 元数据 | 默认否；GPL 开关可开 |
| x265 | GPL-2.0-or-later / 商业 | HEVC 编码 | 默认否；仅 full/custom；GPLv3 兼容，专利另计 |

## 3.3 开源治理与转闭源

**已决定 GPLv3 + CLA**：

- 已发布开源版本永久保持 GPLv3，不收回。
- 新版本可以增加闭源功能/模块；历史版本仍可 fork。
- CLA 允许新贡献用于新版本的 GPLv3/商业/双许可发布，不改变历史版本。
- 与 Qt LGPLv3 动态链接兼容；默认 core 不使用 GPL/AGPL，给未来双许可保留空间。
- 新版本闭源：优先通过 CLA 支持的双许可/商业许可，或独立进程/工具实现；不能把已发布 GPLv3 代码直接改为闭源。

**新版本商业/闭源前清理**：历史版本可获取；新代码 CLA；core 无 GPL；LGPL 动态；专利/版权确认；商标；社区公告；法务复核。

## 3.4 专利/版权构建

| 构建 | HEIC 读 | HEIC 写 | AVIF | JXL/RAW | 分发 |
|---|---|---|---|---|---|
| standard | ❌ | ❌ | ✅ | ❌ | 默认/公开 |
| full | ✅ | ✅（x265） | ✅ | ✅ | 开发者/发行者构建；GPL on |
| custom | 可选 | 可选 | 可选 | 可选 | 构建者自行确认 GPL/专利 |

- 编译开关不等于专利/版权许可；构建者/发行者自行确认。
- `standard` 默认不含 HEIC/HEVC 符号/插件/UI 入口。
- UI/CLI 显示 patentRisk/compiled/enabled/reason/buildProfile；不提供运行时绕过。

## 3.5 打包/签名要点

- Windows：windeployqt + Inno Setup；per-user；**当前无签名** + SHA-256；长路径 manifest。
- macOS：macdeployqt + universal2；**当前无签名/公证** + SHA-256；未来 Developer ID/notarytool/staple。
- Linux：linuxdeploy + plugin-qt + appimagetool；Ubuntu 20.04 基线；X11/Wayland 双测。
- CI：三平台 + standard/full/custom + 符号扫描 + SBOM。

## 3.6 体积/性能估算

| 组成 | Windows | macOS | Linux |
|---|---|---|---|
| Qt/依赖 | 20–30 MB | 28–38 MB | 22–32 MB |
| codecs/矢量/资源 | 10–16 MB | 12–18 MB | 10–16 MB |
| 安装包估算 | 30–60 MB | 40–70 MB | 60–90 MB |

性能估算：24MP JPEG 解码 150–400ms；编码 q85 250–600ms；SVG 1024px 30–300ms；12MP→WebP 200–500ms/张；100 张 30–50s 目标/60s 门槛（8 核，4 并发）。M0 实测复核。

# 4 UI/UX

## 4.1 主窗口

![主窗口线框](../assets/amickpic-main-window.png)

## 4.2 布局

- 三栏 + 底部队列：左侧文件夹/文件列表；中间查看器；右侧信息/转换/预设；底部队列。
- 查看器是主角：光栅深色画布/棋盘；矢量按缩放重渲染；动画控制条。
- 右侧检查器：源类型（光栅/矢量）、输出格式、质量、尺寸/DPI、元数据、输出目录、命名、预计体积、主按钮。
- 队列：状态/进度/输出/耗时/错误；开始/暂停/取消/清空。

## 4.3 关键流程

- **单图光栅**：打开 → 选格式/质量 → 转换 → 成功 toast/打开目录；失败给错误码 + 建议 + 重试。
- **SVG**：打开 → 查看 viewBox/固有尺寸 → 选光栅目标 → 输入宽/高/长边/DPI → 按目标像素渲染 → 编码。
- **批量**：多选/文件夹 → 队列 → 批量对话框三步 → 运行 → 汇总/报告/失败重试。
- **专利/版权格式**：格式下拉显示徽标/原因；未编译时解释“构建时启用”，不提供强制启用。

## 4.4 快捷键与无障碍

- Ctrl+O 打开；Ctrl+S 保存副本；Ctrl+B 批量；Ctrl+Enter 转换；Ctrl+0 适应；Ctrl+1 1:1；F11 全屏；方向键切图。
- 全键盘可完成核心任务；焦点 2px 可见；对比度 WCAG AA；状态不只靠颜色。
- 中英文完整；150% 字体不截断；屏幕阅读器可读控件/进度/矢量状态/专利徽标。

# 5 测试与验收

## 5.1 策略

| 层级 | 方法 | 频率 |
|---|---|---|
| 单元 | QtTest；纯函数/类；假 codec/renderer | 每次 PR |
| 集成 | codec/vector 往返、流水线、队列、CLI | 每次 PR |
| 黄金图 | 像素/SSIM/PSNR/ΔE/矢量差异 | 每次 PR（小集）/夜间 |
| UI | QTest + 手工探索 | 冒烟/每迭代 |
| 性能 | 固定语料/硬件 | 夜间/发布前 |
| 安全 | 畸形语料、SVG XXE/炸弹、路径穿越、fuzz | 夜间/发布前 24h |
| 兼容/安装 | 三平台/双架构/显示协议 | 每迭代/发布前 |
| 构建/许可 | standard/full/custom、符号扫描、SBOM | 每次发布 |
| 无障碍/i18n | 键盘、屏幕阅读器、伪本地化 | 发布前 |

## 5.2 测试环境

- Windows 10 21H2 / 11 22H2 x64；macOS 12/13/14 Intel+ARM；Ubuntu 20.04/22.04 X11+Wayland；Fedora 38/40。
- 100/125/150/200% DPI；双屏混合 DPI；SMB/NFS/只读/FAT32；中文/emoji/长路径。
- Release/standard、full、custom、Debug、ASan/UBSan/TSan；仅 Qt6。

## 5.3 用例覆盖

| 域 | 用例数 | 重点 |
|---|---|---|
| 打开/导入 | 12 | 拖放、文件夹、内容识别、损坏 |
| 查看/导航 | 12 | 缩放/平移、动画、多页、大图 |
| 元数据 | 6 | EXIF 方向、ICC、损坏 |
| 转换 | 25 | 格式、质量、尺寸、元数据、命名、冲突、取消 |
| 队列 | 8 | 进度、取消、失败、报告、10k 项 |
| CLI | 8 | 退出码、JSON、dry-run、headless |
| UI/UX | 8 | 键盘、DPI、主题、i18n、状态 |
| 兼容 | 7 | 三平台、网络盘、混合 DPI |
| 安全 | 8 | 畸形、像素炸弹、路径穿越、校验和/签名、fuzz |
| 性能/可靠 | 14 | 启动、预览、批量、内存、soak |
| **矢量** | **12** | 查看/缩放、栅格化、透明、SVGZ、安全、无光栅→矢量 |
| **构建/许可** | **10** | standard 默认隔离、full/custom、能力表、SBOM |

> 合计约 130 条；完整表见 XLSX。

## 5.4 性能/安全/兼容门槛

- 性能：启动/预览/批量/内存/取消/SVG 关键项达标；回归劣化 >15% 阻断发布。
- 安全：畸形语料不崩溃；SVG XXE/脚本/外部 URL/解压炸弹测试通过；fuzz 24h 无未处理崩溃。
- 兼容：三平台安装/运行/卸载；macOS 无签名 DMG（公证延期）；Linux AppImage 干净机；HiDPI/Unicode/长路径。
- 可靠性：1000 次连续转换成功率 ≥99.9%；8h soak 无泄漏；中途杀进程无半成品。

## 5.5 发布门槛

P0/P1=0；P2 ≤5 且有规避；用例执行率 100%、通过率 ≥98%；矢量/构建预设通过；`standard` 无高风险 codec；`full`/`custom` 配置可查；性能/安全/兼容/无障碍/许可证达标；三平台无签名发布可校验（签名/公证延期）。

# 6 项目计划与风险

## 6.1 阶段与里程碑

| 阶段 | 周期 | 目标 | 退出条件 |
|---|---|---|---|
| M0 立项/验证 | W1–W2 | 打掉最大不确定性 | Qt6、SVG、专利、许可、打包验证 |
| M1 骨架 | W3–W5 | 可打开/查看 | 光栅+SVG、CI 绿 |
| M2 Alpha | W6–W8 | 可单张转换 | 10+ 格式、SVG 栅格化、EXIF/ICC |
| M3 Beta | W9–W10 | 可批量/脚本化 | 100 张批量、CLI、构建配置 |
| M4 RC | W11–W12 | 可安装 | 三平台包、无签名发布、性能 |
| M5 GA | W13–W15 | 可发布 | P0/P1=0、通过率 ≥98% |

## 6.2 工作量

约 130 人天（26 人周）+ 20% 缓冲 ≈ 31 人周。1 名资深开发 + 0.5 QA + 0.3 设计约 15–17 周；2 名开发可压到 11–13 周。加高保真 SVG +2–4 周；加 HEIC `full` 构建 +2–3 周；加 RAW +2–3 周。

## 6.3 Top 风险

| ID | 风险 | 分 | 缓解 |
|---|---|---|---|
| R-01 | HEIC/HEVC 专利/许可 | 20 | `standard` 默认关闭；`full` 由构建者确认；编码器许可 |
| R-02 | 开源许可/CLA/转闭源失败 | 15 | GPLv3+CLA；core 无 GPL；治理；商业/双许可前法务 |
| R-03 | SVG 保真度不足 | 12 | QtSvg 默认；明确限制；resvg/librsvg 可选 |
| R-04 | SVG 安全漏洞 | 15 | 禁脚本/实体/外部资源；限制；fuzz |
| R-05 | macOS 分发/未来公证失败 | 8 | 当前无签名 + SHA-256；未来 CI/自动化和最小 entitlements |
| R-06 | Qt6 升级/LGPL 合规 | 8 | 锁 LTS；回归；notices/源码 |
| R-07 | 大图/大 SVG OOM | 12 | PixelBudget；降采样/分块；64 位 |
| R-08 | 范围蔓延（编辑/AI/云） | 16 | MVP 边界；M2 冻结；变更单 |

## 6.4 质量门禁

G0 需求（范围/矩阵/NFR/许可）→ G1 架构（分层/接口/矢量/线程/安全/构建）→ G2 代码（PR 编译/单测/静态分析/评审）→ G3 测试（P0/P1=0、通过率、性能/矢量/门控）→ G4 发布（签名/公证/SBOM/安装/回滚）。

# 7 竞品与定位

## 7.1 竞品对比

| 产品 | 平台 | 批量 | CLI | 元数据/ICC | SVG 查看/转码 | 许可 |
|---|---|---|---|---|---|---|
| XnConvert | 三平台 | 是 | 否 | 是 | 部分 | 免费 |
| XnView MP | 三平台 | 是 | 部分 | 是 | 部分 | 免费/商业 |
| ImageMagick | 三平台 | 是 | 是 | 部分 | 是（委托库） | Apache-2.0 |
| IrfanView | Windows | 是 | 部分 | 部分 | 否/部分 | 免费（非商业） |
| FastStone | Windows | 是 | 否 | 部分 | 否 | 免费（个人） |
| Squoosh | Web | 部分 | 否 | 部分 | 否 | 免费 |
| Permute | macOS | 是 | 否 | 部分 | 否 | 付费 |
| Amick Pic | 三平台 | 是 | 是 | 是 | 是 | GPLv3 |

## 7.2 差异化

1. **开源免费 + 可审计**：GPLv3 core、SBOM、构建开关。
2. **默认正确**：3 步完成；元数据/方向/Alpha 默认不闯祸。
3. **批量不将就**：队列、取消、失败重试、报告、并发。
4. **CLI 一等公民**：与 GUI 同引擎；JSON；稳定退出码。
5. **光栅/矢量一体**：SVG 清晰查看、按目标像素栅格化。
6. **透明**：预估/报告/专利风险标记。
7. **跨平台一致 + 轻量离线**。

## 7.3 SWOT

| | 有利 | 不利 |
|---|---|---|
| 内部 | 开源 GPLv3、Qt6 跨平台、轻量、批量+CLI、矢量、元数据透明 | 新品牌、格式覆盖需追赶、小团队、专利资源有限；GPL 对企业采用的影响 |
| 外部 | SVG/矢量需求、HEIC/AVIF、隐私意识、开发者工具、企业离线 | 免费竞品强、系统内置、在线工具、专利/许可 |

# 8 格式支持矩阵

## 8.1 v1.0 保证：光栅（Tier A）

| 格式 | 读 | 写 | 动画 | 多页 | Alpha | 位深 | ICC | EXIF |
|---|---|---|---|---|---|---|---|---|
| JPEG | 是 | 是 | — | — | 否 | 8 | 部分 | 是 |
| PNG | 是 | 是 | 否 | — | 是 | 8/16 | 是 | 部分 |
| BMP | 是 | 是 | — | — | 部分 | 8 | 否 | 否 |
| GIF | 是 | 部分 | 是（读） | — | 部分 | 8 索引 | 否 | 否 |
| WebP | 是 | 是 | 是（读） | — | 是 | 8 | 是 | 部分 |
| TIFF | 是 | 是 | — | 是（读） | 是 | 8/16 | 是 | 部分 |
| ICO | 是 | 是 | — | 是（读） | 是 | 8 | 否 | 否 |
| TGA | 是 | 否 | — | — | 是 | 8 | 部分 | 否 |
| Netpbm | 是 | 是 | — | — | 否 | 8 | 否 | 否 |
| XBM/XPM | 是 | 是 | — | — | 部分 | 1/8 | 否 | 否 |
| WBMP | 是 | 是 | — | — | — | 1 | 否 | 否 |
| ICNS | 是 | 是 | — | 部分 | 是 | 8 | 部分 | 否 |

## 8.2 v1.0 保证：矢量（Tier A-Vector）

| 格式 | 读 | 写 | 方向 | 固有尺寸/viewBox | Alpha | 输出 |
|---|---|---|---|---|---|---|
| SVG | 是 | 否 | 矢量→光栅 | 是/是 | 是 | PNG/JPEG/WebP/TIFF/BMP |
| SVGZ | 部分 | 否 | 矢量→光栅 | 是/是 | 是 | 同上（需解压限制） |

## 8.3 可选/授权（Tier B）

| 格式 | 读 | 写 | 版本 | 专利 | 默认 |
|---|---|---|---|---|---|
| HEIC/HEIF | 可选 | 否 | v1.2 只读 | High | OFF |
| HEIC 写 | — | 可选 | full/custom | High | OFF |
| AVIF | 可选 | 可选 | v1.2 | Low | ON（待法务） |
| JPEG XL | 可选 | 可选 | 可选 | Low | OFF |
| JP2 | 可选 | 可选 | 可选 | Low/Medium | OFF |
| RAW | 可选 | 否 | 可选 | Medium | OFF |
| EXR/HDR | 可选 | 可选 | 可选 | None | OFF |
| APNG/GIF 写/TIFF 多页/ICO 多尺寸 | — | 可选 | P1 | None | OFF |
| PDF（矢量） | 可选 | 否 | v1.2 候选 | Low | OFF |

## 8.4 边界说明

- “支持任意格式”是营销语言，工程上必须按矩阵验收。
- 矢量只做“查看 + 栅格化”；不做光栅→矢量。
- SVG 通过 QtSvg 支持 SVG 1.2 Tiny + 部分扩展，不是完整浏览器 SVG。
- TIFF 写 v1.0 单页；ICO 写单尺寸；GIF 写不保证。
- HEIC/HEVC 代码支持但默认关闭；编译开关不等于专利许可。
- PSD/PDF 编辑/DDS/视频不做。

# 9 评审结论与待确认问题

## 9.1 评审检查表

- [ ] 目标用户与前三名场景明确。
- [ ] v1.0 做/不做边界被产品/研发/测试接受。
- [ ] 格式矩阵区分光栅/矢量，并逐项确认。
- [ ] 接受“矢量→光栅”而不做“光栅→矢量”。
- [ ] 专利风险格式标记、默认构建、许可状态明确。
- [ ] NFR 可测量（基准硬件/样本/统计口径）。
- [ ] Qt 6.8 三平台构建/部署/无签名发布验证（签名/公证延期）。
- [ ] SVG 查看/栅格化/安全方案可实现、可测试。
- [ ] `standard` 默认不含高风险 codec；`full`/`custom` 配置可查。
- [ ] 线程模型避免 UI 阻塞/QImage 跨线程误用/取消延迟。
- [ ] 元数据/ICC 策略可实现、可测试。
- [ ] 大图/大 SVG 内存保护有应用层预算。
- [ ] CLI 与 GUI 共享同一引擎。
- [x] 最终许可证与 CLA 方案确认（GPLv3+CLA）。
- [ ] core 无 GPL/AGPL；x265/Exiv2 不在 core。
- [ ] Qt LGPL 合规/notices/源码 offer 有执行清单。
- [ ] HEIC/HEVC 专利初筛完成；构建开关默认关闭。
- [x] standard/full/custom 构建预设与发布规则明确（M0 设定）。
- [x] SBOM/商标/fork 政策明确。
- [ ] 15–17 周估算基于 WBS；关键路径前置。
- [ ] 测试环境覆盖三平台/双架构/HiDPI/Wayland/Unicode/SVG。
- [ ] 发布门槛可执行；有砍功能预案。

## 9.2 待确认问题

| ID | 问题 | 建议 |
|---|---|---|
| Q-01 | 最终许可证？ | **GPLv3 + CLA（已决定）** |
| Q-02 | 是否接受 CLA？ | 是（个人+企业；已创建） |
| Q-03 | 是否承诺“已开源版本不收回，新版本可加闭源功能”？ | 是（已写入 README） |
| Q-04 | `standard` 默认包含哪些格式？ | 常用；AVIF ON；HEIC/RAW/JXL/EXR OFF |
| Q-05 | `full` 构建是否随官方二进制发布？ | **不随官方二进制分发；官方只发布 `standard`** |
| Q-06 | SVG 保真度？ | QtSvg 默认 + sanitizer；resvg 后续可选 |
| Q-07 | 是否支持 PDF/EPS/AI？ | PDF v1.2 候选；EPS/AI 不做 |
| Q-08 | 构建预设谁维护？ | 发布负责人 + 构建配置/SBOM |
| Q-09 | 签名账号是否已有？ | **暂不签名；无签名发布 + SHA-256** |
| Q-10 | 首发语言？ | 中英；i18n 预留 |
| Q-11 | 团队与工期？ | 15–17 周，30–35 人周 |
| Q-12 | 商标/fork 政策？ | 已发布 TRADEMARK 政策（注册待法务） |

## 9.3 建议决议

**建议“有条件通过”**，条件：

1. 已决定 **GPLv3+CLA**；历史版本承诺、CLA、治理文件已创建。
2. `standard`/`full`/`custom` 构建预设与默认格式已按 M0 决定；专利/版权由构建者选择。
3. SVG 保真度目标已定：QtSvg 默认 + sanitizer；resvg 后续可选。
4. 当前**暂不签名**；无签名发布 + SHA-256；签名/公证延期。
5. 接受 15–17 周、30–35 人周基线，并预留 20% 缓冲。
6. 接受“光栅↔光栅、矢量→光栅”的矩阵，不做光栅→矢量。

# 附录 A 参考资料

- Qt 6.8 Releases：https://doc.qt.io/qt-6.8/qt-releases.html
- Qt 6 QImageReader（allocationLimit）：https://doc.qt.io/qt-6/qimagereader.html#setAllocationLimit
- Qt 6 SVG Extensions：https://doc.qt.io/qt-6/svgextensions.html
- Qt 6 QSvgRenderer：https://doc.qt.io/qt-6/qsvgrenderer.html
- Qt LGPL 义务：https://www.qt.io/development/open-source-lgpl-obligations
- Qt 5.15.19 发布：https://www.qt.io/blog/commercial-lts-qt-5.15.19-released
- KDE Qt5 Patch Collection：https://community.kde.org/Qt5PatchCollection
- GNU GPL v3：https://www.gnu.org/licenses/gpl-3.0.txt
- libheif：https://github.com/strukturag/libheif
- libavif：https://github.com/AOMediaCodec/libavif
- LibRaw：https://www.libraw.org/about
- libexif：https://libexif.github.io/
- Exiv2：https://dev.exiv2.org/projects/exiv2/wiki/Start_Page
- x265：https://x265.readthedocs.io/
- Kvazaar：https://github.com/ultravideo/kvazaar
- resvg：https://github.com/RazrFalcon/resvg
- librsvg：https://gitlab.gnome.org/GNOME/librsvg
- Apple 公证：https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution
- linuxdeploy：https://github.com/linuxdeploy/linuxdeploy
- Inno Setup：https://jrsoftware.org/isinfo.php
