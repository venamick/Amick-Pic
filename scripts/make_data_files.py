# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Amick Pic contributors
# -*- coding: utf-8 -*-
"""Generate the machine-readable format matrix and requirement traceability CSV."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

# format,id,extensions,category,direction,read,write,animation,multipage,alpha,bit_depth,icc,exif,tier,v1_0,patent_risk,build_flag,default_build,codec,notes
FORMATS = [
    ("JPEG", "jpeg", ".jpg .jpeg .jpe", "Raster", "Raster->Raster", "yes", "yes", "n/a", "n/a", "no", "8", "partial", "yes", "A", "yes", "None", "", "yes", "Qt qjpeg / libjpeg-turbo", "CMYK 尽力转 sRGB；色度采样 P1"),
    ("PNG", "png", ".png", "Raster", "Raster->Raster", "yes", "yes", "no", "n/a", "yes", "8/16", "yes", "partial", "A", "yes", "None", "", "yes", "Qt qpng / libpng", "16-bit 需 M0 实测；APNG 另列"),
    ("BMP", "bmp", ".bmp .dib", "Raster", "Raster->Raster", "yes", "yes", "n/a", "n/a", "partial", "8", "no", "no", "A", "yes", "None", "", "yes", "Qt", "32-bit BMP 可带 Alpha；无 ICC"),
    ("GIF", "gif", ".gif", "Raster", "Raster->Raster", "yes", "partial", "yes", "n/a", "partial", "8 (indexed)", "no", "no", "A", "read; write P1", "None", "AMICKPIC_ENABLE_GIF_WRITE", "yes (read)", "Qt qgif", "动画读；v1.0 不保证写"),
    ("WebP", "webp", ".webp", "Raster", "Raster->Raster", "yes", "yes", "yes", "n/a", "yes", "8", "yes", "partial", "A", "yes", "None/Low", "", "yes", "Qt qwebp / libwebp", "动画读；写静态；动图写 P1"),
    ("TIFF", "tiff", ".tif .tiff", "Container", "Raster->Raster", "yes", "yes", "n/a", "yes", "yes", "8/16", "yes", "partial", "A", "yes", "None", "", "yes", "Qt qtiff / libtiff", "多页读；单页写；LZW/无压缩"),
    ("ICO", "ico", ".ico", "Container", "Raster->Raster", "yes", "yes", "n/a", "yes", "yes", "8", "no", "no", "A", "single-size write", "None", "", "yes", "Qt qico", "多尺寸读；多尺寸写 P1"),
    ("TGA", "tga", ".tga .icb .vda .vst", "Raster", "Read-only", "yes", "no", "n/a", "n/a", "yes", "8", "partial", "no", "A", "read", "None", "", "yes", "Qt qtga", "只读"),
    ("Netpbm", "ppm", ".ppm .pgm .pbm", "Raster", "Raster->Raster", "yes", "yes", "n/a", "n/a", "no", "8", "no", "no", "A", "yes", "None", "", "yes", "Qt", "P1 16-bit"),
    ("XBM", "xbm", ".xbm", "Raster", "Raster->Raster", "yes", "yes", "n/a", "n/a", "n/a", "1", "no", "no", "A", "yes", "None", "", "yes", "Qt", "旧图标格式"),
    ("XPM", "xpm", ".xpm", "Raster", "Raster->Raster", "yes", "yes", "n/a", "n/a", "partial", "8 (indexed)", "no", "no", "A", "yes", "None", "", "yes", "Qt", "X11 图标"),
    ("WBMP", "wbmp", ".wbmp", "Raster", "Raster->Raster", "yes", "yes", "n/a", "n/a", "n/a", "1", "no", "no", "A", "yes", "None", "", "yes", "Qt", "阈值/抖动 P1"),
    ("ICNS", "icns", ".icns", "Container", "Raster->Raster", "yes", "yes", "n/a", "partial", "yes", "8", "partial", "no", "A", "yes", "None", "", "yes", "Qt imageformats", "多尺寸能力以实测为准"),
    ("SVG", "svg", ".svg", "Vector", "Vector->Raster", "yes", "no", "n/a", "n/a", "yes", "vector", "no", "no", "A", "read + rasterize", "None", "", "yes", "QtSvg QSvgRenderer", "SVG 1.2 Tiny + 部分扩展；目标像素渲染"),
    ("SVGZ", "svgz", ".svgz", "Vector", "Vector->Raster", "partial", "no", "n/a", "n/a", "yes", "vector", "no", "no", "A", "read + rasterize (verify)", "None", "", "yes (verify)", "QtSvg/gzip", "解压比/大小限制"),
    ("HEIC/HEIF", "heif", ".heic .heif", "Raster", "Read-only", "partial", "no", "partial", "partial", "yes", "10", "yes", "yes", "B", "full/custom", "High", "AMICKPIC_ENABLE_HEIF_READ", "no (standard)", "libheif + libde265", "LGPL-3；HEVC 专利；构建者确认许可"),
    ("HEIC encode", "heic", ".heic", "Raster", "Raster->Raster", "n/a", "partial", "n/a", "n/a", "yes", "10", "yes", "yes", "B", "full/custom", "High", "AMICKPIC_ENABLE_HEIC_ENCODE", "no (standard)", "x265 (GPL-2.0-or-later) / commercial HEVC", "仍需 HEVC 专利；x265 可进 GPLv3 full"),
    ("AVIF", "avif", ".avif", "Raster", "Raster->Raster", "partial", "partial", "partial", "n/a", "yes", "10/12", "yes", "yes", "B", "v1.2 / standard", "Low", "AMICKPIC_ENABLE_AVIF", "yes", "libavif + dav1d/aom/SVT-AV1", "BSD；编码速度/内存"),
    ("JPEG XL", "jxl", ".jxl", "Raster", "Raster->Raster", "partial", "partial", "partial", "n/a", "yes", "8/16", "yes", "yes", "B", "optional", "Low", "AMICKPIC_ENABLE_JXL", "no", "libjxl", "BSD-3；生态接受度"),
    ("JP2", "jp2", ".jp2 .j2k", "Raster", "Raster->Raster", "partial", "partial", "n/a", "n/a", "yes", "8/16", "yes", "partial", "B", "optional", "Low/Medium", "AMICKPIC_ENABLE_JP2", "no", "OpenJPEG/JasPer", "非默认；需编解码库"),
    ("EXR", "exr", ".exr", "Raster", "Raster->Raster", "partial", "partial", "n/a", "n/a", "yes", "16/32f", "partial", "partial", "B", "optional", "None", "AMICKPIC_ENABLE_EXR", "no", "OpenEXR", "HDR/多通道"),
    ("HDR", "hdr", ".hdr", "Raster", "Raster->Raster", "partial", "partial", "n/a", "n/a", "no", "32f", "no", "no", "B", "optional", "None", "AMICKPIC_ENABLE_HDR", "no", "Radiance RGBE", "需求小"),
    ("RAW", "raw", ".cr2 .nef .arw .dng", "Raster", "Read-only", "partial", "no", "n/a", "n/a", "n/a", "12/14/16", "partial", "yes", "B", "optional read-only", "Medium", "AMICKPIC_ENABLE_RAW", "no", "LibRaw", "LGPL-2.1 或 CDDL-1.0"),
    ("APNG", "apng", ".apng .png", "Raster", "Raster->Raster", "partial", "partial", "yes", "n/a", "yes", "8", "yes", "partial", "B", "P1", "None", "AMICKPIC_ENABLE_APNG", "no", "libpng/自研", "Qt6 不原生"),
    ("PDF", "pdf", ".pdf", "Vector", "Vector->Raster", "partial", "no", "n/a", "yes", "yes", "vector", "partial", "no", "B", "v1.2 candidate", "Low", "AMICKPIC_ENABLE_PDF", "no", "PDFium", "首页/指定页；不是 PDF 编辑"),
    ("EPS/AI", "eps", ".eps .ai", "Vector", "none", "no", "no", "n/a", "n/a", "n/a", "vector", "n/a", "n/a", "C", "no", "Medium", "", "no", "none", "Ghostscript AGPL/复杂；不做"),
    ("PSD", "psd", ".psd", "Raster", "none", "no", "no", "n/a", "n/a", "n/a", "n/a", "n/a", "n/a", "C", "no", "None", "", "no", "none", "图层复杂；非光栅转换目标"),
    ("DDS", "dds", ".dds", "Raster", "none", "no", "no", "n/a", "n/a", "n/a", "n/a", "n/a", "n/a", "C", "no", "None", "", "no", "Qt plugin disabled", "默认禁用；安全/维护"),
]

with (DOCS / "09-格式支持矩阵.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["format", "id", "extensions", "category", "direction", "read", "write",
                "animation", "multipage", "alpha", "bit_depth", "icc", "exif", "tier",
                "v1_0", "patent_risk", "build_flag", "default_build", "codec", "notes"])
    for row in FORMATS:
        w.writerow(row)

TRACE = [
    # req_id, requirement, design_module, tests, priority
    ("FR-OPEN-001", "文件对话框打开单图", "DocumentController / CodecRegistry", "TC-OPEN-001", "M"),
    ("FR-OPEN-002", "拖放打开", "MainWindow / DropHandler", "TC-OPEN-002/003/004", "M"),
    ("FR-OPEN-003", "打开文件夹浏览", "FileListModel / DirectoryScanner", "TC-OPEN-005", "M"),
    ("FR-OPEN-004", "递归导入", "DirectoryScanner", "TC-OPEN-006", "S"),
    ("FR-OPEN-005", "剪贴板粘贴", "ClipboardController", "TC-OPEN-007", "S"),
    ("FR-OPEN-006", "最近文件", "SettingsStore / RecentFiles", "TC-OPEN-012", "S"),
    ("FR-OPEN-007", "命令行/文件关联打开", "SingleInstance / QFileOpenEvent", "TC-OPEN-010", "M"),
    ("FR-OPEN-008", "内容优先识别", "CodecRegistry::probe", "TC-OPEN-008", "M"),
    ("FR-OPEN-009", "损坏/不支持处理", "ErrorMapper / UI ErrorState", "TC-OPEN-009/011", "M"),
    ("FR-VIEW-001", "适应/1:1/缩放", "ImageView / VectorView", "TC-VIEW-001/002/003", "M"),
    ("FR-VIEW-002", "平移", "ImageView / VectorView", "TC-VIEW-004", "M"),
    ("FR-VIEW-003", "视图旋转/翻转", "ImageView", "TC-VIEW-005", "M"),
    ("FR-VIEW-004", "动画播放/暂停/逐帧", "AnimationController", "TC-VIEW-006/007", "M"),
    ("FR-VIEW-005", "多页/多帧导航", "FrameNavigator", "TC-VIEW-008/009", "S"),
    ("FR-VIEW-006", "缩略图列表", "ThumbnailService / FileListModel", "TC-VIEW-010", "M"),
    ("FR-VIEW-009", "深色/浅色/跟随系统", "ThemeManager", "TC-UI-003", "M"),
    ("FR-VIEW-010", "大图降采样预览", "PixelBudget / DecodeOptions", "TC-VIEW-012", "M"),
    ("FR-META-001", "基本信息", "MetadataPanel", "TC-META-001", "M"),
    ("FR-META-002", "EXIF 查看", "MetadataReader / libexif", "TC-META-001/002", "M"),
    ("FR-META-003", "ICC 查看", "ColorProfile / QColorSpace", "TC-META-003", "M"),
    ("FR-META-004", "XMP/IPTC 查看", "MetadataReader / XMP SDK", "TC-META-005", "S"),
    ("FR-CONV-001", "单图转换", "ConversionPipeline", "TC-CONV-001..025", "M"),
    ("FR-CONV-002", "批量转换", "JobScheduler / BatchDialog", "TC-QUEUE-001..008", "M"),
    ("FR-CONV-003", "目标格式选择", "CodecRegistry capabilities / FeatureRegistry", "TC-CONV-001..010 / TC-LIC-005", "M"),
    ("FR-CONV-004", "质量/压缩参数", "EncodeOptions / codec mapping", "TC-CONV-011/012/013", "M"),
    ("FR-CONV-005", "尺寸调整", "ResizeSpec / TransformPipeline", "TC-CONV-014/015", "M"),
    ("FR-CONV-006", "重采样滤镜", "TransformPipeline", "TC-CONV-014", "S"),
    ("FR-CONV-007", "色彩空间/ICC", "ColorPipeline / lcms2", "TC-CONV-018", "M"),
    ("FR-CONV-008", "元数据策略", "MetadataPolicy / MetadataWriter", "TC-CONV-016/017", "M"),
    ("FR-CONV-009", "透明与背景", "TransformPipeline / Flatten", "TC-CONV-002/003 / TC-VEC-004/005", "M"),
    ("FR-CONV-010", "命名模板", "NameTemplate / NameSanitizer", "TC-CONV-019", "M"),
    ("FR-CONV-011", "输出目录/冲突策略", "OutputSpec / CollisionResolver", "TC-CONV-020/025", "M"),
    ("FR-CONV-012", "预设", "PresetStore", "TC-UI-007", "M"),
    ("FR-CONV-013", "转换前预估", "EstimationService", "TC-UI-007", "S"),
    ("FR-CONV-014", "转换后校验", "OutputVerifier", "TC-CONV-024", "M"),
    ("FR-CONV-016", "批量失败重试", "JobScheduler::retryFailed", "TC-QUEUE-005", "S"),
    ("FR-QUEUE-001", "任务队列", "QueueModel / JobScheduler", "TC-QUEUE-001", "M"),
    ("FR-QUEUE-002", "进度与 ETA", "ProgressAggregator", "TC-QUEUE-002", "M"),
    ("FR-QUEUE-003", "取消/暂停", "CancellationToken / JobScheduler", "TC-QUEUE-003/004", "M"),
    ("FR-QUEUE-004", "并发控制", "JobScheduler", "TC-CLI-007 / TC-REL-003", "M"),
    ("FR-QUEUE-005", "失败处理", "JobResult / ErrorMapper", "TC-QUEUE-005", "M"),
    ("FR-QUEUE-006", "报告导出", "BatchReport", "TC-QUEUE-006 / TC-CLI-003", "M"),
    ("FR-CLI-001", "convert 子命令", "CliApplication / ConvertCommand", "TC-CLI-001/002", "M"),
    ("FR-CLI-003", "机器可读输出", "JsonReportWriter", "TC-CLI-006", "M"),
    ("FR-CLI-004", "退出码", "CliApplication", "TC-CLI-003/004", "M"),
    ("FR-CLI-005", "dry-run", "ConvertCommand", "TC-CLI-005", "S"),
    ("FR-CLI-008", "无 GUI 依赖", "amickpic_cli target", "TC-CLI-008", "M"),
    ("FR-VEC-001", "打开 SVG/SVGZ", "VectorDocument / VectorRegistry", "TC-VEC-001/006", "M"),
    ("FR-VEC-002", "矢量查看", "VectorView", "TC-VEC-001", "M"),
    ("FR-VEC-003", "缩放重渲染", "VectorView / IVectorRenderer", "TC-VEC-002", "M"),
    ("FR-VEC-004", "指定像素栅格化", "RenderOptions / VectorPipeline", "TC-VEC-003", "M"),
    ("FR-VEC-005", "DPI/尺寸预设", "ResizeSpec.dpi", "TC-VEC-003", "S"),
    ("FR-VEC-006", "透明/背景", "RenderOptions / Flatten", "TC-VEC-004/005", "M"),
    ("FR-VEC-007", "批量 SVG", "JobScheduler / VectorPipeline", "TC-VEC-009", "M"),
    ("FR-VEC-008", "不支持光栅→矢量", "CodecRegistry / CLI validation", "TC-VEC-008", "M"),
    ("FR-VEC-009", "SVG 安全", "SvgSanitizer / XML limits", "TC-VEC-010", "M"),
    ("FR-VEC-010", "复杂特性降级", "IVectorRenderer warnings", "TC-VEC-007", "M"),
    ("FR-VEC-011", "高保真后端", "ResvgRenderer/LibrsvgRenderer", "TC-VEC-012", "S"),
    ("FR-VEC-012", "SVGZ 解压保护", "VectorRegistry limits", "TC-VEC-006", "M"),
    ("FR-VEC-013", "矢量信息面板", "InfoPanel", "TC-VEC-001", "S"),
    ("FR-LIC-001", "构建配置", "CMake / FeatureRegistry", "TC-LIC-001..009", "M"),
    ("FR-LIC-002", "编译选项", "CMake options", "TC-LIC-001/002", "M"),
    ("FR-LIC-003", "运行时能力表", "FeatureRegistry", "TC-LIC-004", "M"),
    ("FR-LIC-004", "UI 特殊标记", "ConvertPanel / FormatModel", "TC-LIC-005", "M"),
    ("FR-LIC-005", "CLI 能力查询", "FormatsCommand", "TC-LIC-004", "M"),
    ("FR-LIC-006", "未启用错误", "ErrorMapper / Pipeline", "TC-LIC-006", "M"),
    ("FR-LIC-007", "HEIC 读开关", "HeifCodec gating", "TC-LIC-002", "M"),
    ("FR-LIC-008", "HEIC 写开关", "HeicEncodeCodec gating", "TC-LIC-003", "M"),
    ("FR-LIC-009", "构建清单", "Release pipeline / About", "TC-LIC-008", "M"),
    ("FR-LIC-010", "不提供绕过", "UI/CLI policy", "TC-LIC-005/006", "M"),
    ("FR-LIC-011", "standard 默认隔离测试", "CI symbol scan", "TC-LIC-007", "M"),
    ("FR-LIC-012", "full 构建配置/验证", "Release record", "TC-LIC-009", "M"),
    ("FR-LIC-013", "GPL 组件开关", "CMake / license gate", "TC-LIC-010", "M"),
    ("FR-LIC-014", "构建责任说明", "README/build log/About", "TC-LIC-008", "M"),
    ("FR-SYS-001", "设置", "SettingsStore / PreferencesDialog", "TC-UI-003/004", "M"),
    ("FR-SYS-002", "中英文", "TranslationManager", "TC-UI-004", "M"),
    ("FR-SYS-004", "文件关联", "FileAssociation", "TC-COMPAT-001/002/003", "S"),
    ("FR-SYS-006", "日志", "Logging", "TC-REL-005", "M"),
    ("FR-SYS-008", "关于/许可证", "AboutDialog / notices / SBOM", "TC-LIC-008", "M"),
    ("FR-SYS-010", "高 DPI/多屏", "ThemeManager / Qt HighDPI", "TC-UI-002 / TC-COMPAT-007", "M"),
    ("FR-SYS-011", "长路径/Unicode", "PathUtils", "TC-OPEN-010 / TC-COMPAT-005", "M"),
    ("NFR-PERF-001", "冷启动 ≤1.5s", "Startup / lazy init", "TC-PERF-001", "M"),
    ("NFR-PERF-002", "24MP 预览 ≤500ms", "DecodeOptions / scaled decode", "TC-PERF-002", "M"),
    ("NFR-PERF-005", "100 张批量 ≤60s", "JobScheduler / codec", "TC-PERF-005", "M"),
    ("NFR-PERF-007", "单图内存 ≤350MB", "PixelBudget / cache", "TC-PERF-006", "M"),
    ("NFR-PERF-010", "取消 ≤500ms", "CancellationToken", "TC-PERF-007", "M"),
    ("NFR-PERF-013", "SVG 1024px ≤300ms", "VectorPipeline / QtSvg", "TC-PERF-002 / TC-VEC-003", "M"),
    ("NFR-PERF-014", "SVG 缩放重渲染 ≤120ms", "VectorView", "TC-VEC-002", "M"),
    ("NFR-PERF-015", "矢量像素上限", "PixelBudget / RenderOptions", "TC-VEC-011", "M"),
    ("NFR-REL-001", "转换成功率 ≥99.9%", "Pipeline / codec", "TC-REL-002", "M"),
    ("NFR-REL-003", "原子写", "OutputSink / QSaveFile", "TC-REL-001 / TC-CONV-023", "M"),
    ("NFR-SEC-001", "默认无网络", "NetworkPolicy / no QtNetwork", "TC-SEC-006", "M"),
    ("NFR-SEC-002", "不可信输入限制", "PixelBudget / codec limits", "TC-SEC-001/002", "M"),
    ("NFR-SEC-004", "路径限制", "PathUtils / NameSanitizer", "TC-SEC-003/004", "M"),
    ("NFR-SEC-005", "无签名发布/SHA-256（签名延期）", "Release pipeline", "TC-SEC-007", "M"),
    ("NFR-SEC-010", "SVG 安全", "SvgSanitizer / XML parser", "TC-VEC-010", "M"),
    ("NFR-SEC-011", "专利构建隔离", "CMake / CI symbol scan", "TC-LIC-007", "M"),
    ("NFR-COMPAT-001", "Win10/11", "CI / packaging", "TC-COMPAT-001", "M"),
    ("NFR-COMPAT-002", "macOS 11+ arm64/x86_64", "CI / universal2", "TC-COMPAT-002", "M"),
    ("NFR-COMPAT-003", "Linux glibc 2.31+ X11/Wayland", "CI / AppImage", "TC-COMPAT-003/004", "M"),
    ("NFR-USA-001", "3 分钟首次转换", "UX / defaults", "TC-UI-001", "M"),
    ("NFR-USA-002", "键盘全流程", "Shortcuts / focus", "TC-UI-001/008", "M"),
    ("NFR-LEGAL-001", "core 无 GPL", "SBOM / license gate", "TC-LIC-010", "M"),
    ("NFR-LEGAL-002", "Qt LGPL 合规", "Release notices/source offer", "TC-LIC-008", "M"),
    ("NFR-LEGAL-003", "GPLv3+CLA/SBOM", "Governance / release", "TC-LIC-008", "M"),
    ("NFR-LEGAL-004", "专利风险门控", "Build profiles", "TC-LIC-001..009", "M"),
    ("NFR-LEGAL-006", "CLA 记录", "Governance", "TC-LIC-008", "S"),
    ("NFR-LEGAL-007", "商标/fork 政策", "Governance", "TC-LIC-008", "S"),
    ("NFR-SIZE-001", "Windows 包 ≤60MB", "Packaging / ICU", "TC-COMPAT-001", "M"),
]

with (DOCS / "11-需求追踪矩阵.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["requirement_id", "requirement", "design_module", "test_cases", "priority"])
    for row in TRACE:
        w.writerow(row)

print("wrote", DOCS / "09-格式支持矩阵.csv")
print("wrote", DOCS / "11-需求追踪矩阵.csv")
print("formats:", len(FORMATS), "trace rows:", len(TRACE))

