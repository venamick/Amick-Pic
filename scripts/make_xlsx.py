# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Amick Pic contributors
# -*- coding: utf-8 -*-
"""Generate the Amick Pic test case and traceability workbook."""
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables" / "AmickPic-测试用例与追踪表.xlsx"

NAVY = "1F3A5F"
BLUE = "2F6FED"
LIGHT_BLUE = "E8F0FF"
LIGHT_GRAY = "F4F6F8"
GREEN = "E6F4EA"
RED = "FDE7E9"
ORANGE = "FFF4E5"
YELLOW = "FFF9DB"
WHITE = "FFFFFF"
BORDER = "D9DFE7"

thin = Side(style="thin", color=BORDER)
BORDER_ALL = Border(left=thin, right=thin, top=thin, bottom=thin)


def case(cid, module, req, prio, typ, title, pre, steps, expected, data, auto):
    return [cid, module, req, prio, typ, title, pre, steps, expected, data, auto, "未执行", "", ""]


CASES = [
    # OPEN
    case("TC-OPEN-001", "打开/导入", "FR-OPEN-001", "P0", "功能", "文件对话框打开 JPEG",
         "应用已启动；准备 4000×3000 JPEG",
         "1. Ctrl+O\n2. 选择 JPEG\n3. 观察查看器与信息面板",
         "图片显示；尺寸/格式/大小正确；无 UI 阻塞", "photo_2026_12.jpg", "自动"),
    case("TC-OPEN-002", "打开/导入", "FR-OPEN-002", "P0", "功能", "拖放单文件",
         "应用已启动", "1. 从资源管理器拖入 JPEG 到窗口\n2. 释放",
         "打开图片；拖放高亮消失；状态栏更新", "photo.jpg", "手工"),
    case("TC-OPEN-003", "打开/导入", "FR-OPEN-002", "P0", "功能", "拖放多文件",
         "准备 5 张不同格式图片", "1. 多选并拖入窗口\n2. 观察文件列表",
         "5 张加入列表；当前项打开；顺序稳定", "5 张混合格式", "手工"),
    case("TC-OPEN-004", "打开/导入", "FR-OPEN-002", "P1", "功能", "拖放文件夹",
         "准备含 10 张图片的文件夹", "1. 拖入文件夹\n2. 等待扫描",
         "导入支持的图片；非图片被过滤；计数正确", "folder/10 images", "手工"),
    case("TC-OPEN-005", "打开/导入", "FR-OPEN-003", "P1", "功能", "打开文件夹（非递归）",
         "文件夹含子目录图片", "1. Ctrl+Shift+O 选择文件夹\n2. 查看列表",
         "仅当前层；排序/过滤可用；不阻塞 UI", "folder with subdir", "自动"),
    case("TC-OPEN-006", "打开/导入", "FR-OPEN-004", "P2", "功能", "递归导入",
         "含多层子目录图片", "1. 勾选递归\n2. 选择根目录\n3. 观察计数",
         "子目录图片加入；显示将导入数量；可取消", "recursive tree", "手工"),
    case("TC-OPEN-007", "打开/导入", "FR-OPEN-005", "P1", "功能", "剪贴板粘贴位图",
         "剪贴板含截图", "1. Ctrl+V\n2. 另存为 PNG",
         "打开未命名文档；可另存；尺寸正确", "clipboard screenshot", "手工"),
    case("TC-OPEN-008", "打开/导入", "FR-OPEN-008", "P1", "功能", "扩展名错误但内容有效",
         "把 PNG 改名为 .jpg", "1. 打开该文件\n2. 查看信息",
         "按内容识别为 PNG；提示实际格式；可转换", "mismatch.png.jpg", "自动"),
    case("TC-OPEN-009", "打开/导入", "FR-OPEN-009", "P0", "异常", "损坏文件",
         "准备截断 JPEG/零字节文件", "1. 打开损坏文件\n2. 观察错误",
         "不崩溃；AMP-1002；可继续打开其他文件", "truncated.jpg/empty.bin", "自动"),
    case("TC-OPEN-010", "打开/导入", "FR-SYS-011", "P1", "兼容", "Unicode/长路径/空格",
         "准备中文/emoji/300+ 字符路径", "1. 打开文件\n2. 查看路径/另存",
         "正常打开；路径不截断；另存成功", "中文😀 空格/长路径", "自动"),
    case("TC-OPEN-011", "打开/导入", "FR-OPEN-009", "P0", "异常", "不支持格式",
         "准备 PSD/未知扩展名", "1. 打开文件\n2. 观察提示",
         "AMP-1001；说明原因；不崩溃；可关闭提示", "test.psd/test.xyz", "自动"),
    case("TC-OPEN-012", "打开/导入", "FR-OPEN-006", "P1", "功能", "最近文件失效",
         "最近列表含已删除文件", "1. 点击该最近项\n2. 观察",
         "提示文件不存在；从列表移除；不崩溃", "deleted.jpg", "手工"),

    # VIEW
    case("TC-VIEW-001", "查看/导航", "FR-VIEW-001", "P0", "功能", "适应窗口",
         "打开 4000×3000 JPEG", "1. 按 Ctrl+0\n2. 观察",
         "图片完整可见；留边距；状态栏缩放正确", "photo.jpg", "自动"),
    case("TC-VIEW-002", "查看/导航", "FR-VIEW-001", "P0", "功能", "实际大小 1:1",
         "打开大图", "1. 按 Ctrl+1\n2. 拖拽",
         "像素 1:1；可平移；不模糊", "photo.jpg", "自动"),
    case("TC-VIEW-003", "查看/导航", "FR-VIEW-001", "P0", "功能", "滚轮缩放",
         "打开图片", "1. 滚轮缩放\n2. 移动鼠标再缩放",
         "以鼠标为中心；范围 5–3200%；不跳变", "photo.jpg", "手工"),
    case("TC-VIEW-004", "查看/导航", "FR-VIEW-002", "P1", "功能", "拖拽平移",
         "图片放大到 200%", "1. 按住左键拖拽\n2. 中键拖拽",
         "跟手；边界合理；无残影", "photo.jpg", "手工"),
    case("TC-VIEW-005", "查看/导航", "FR-VIEW-003", "P1", "功能", "视图旋转/翻转",
         "打开带文字图片", "1. 旋转 90°\n2. 翻转\n3. 切换下一张再回来",
         "仅视图变化；不写文件；状态重置/提示", "text.jpg", "手工"),
    case("TC-VIEW-006", "查看/导航", "FR-VIEW-004", "P0", "功能", "GIF 动画",
         "准备 10 帧循环 GIF", "1. 打开\n2. 播放/暂停/逐帧",
         "播放/暂停/逐帧正常；切图停止；不泄漏内存", "anim.gif", "自动"),
    case("TC-VIEW-007", "查看/导航", "FR-VIEW-004", "P1", "功能", "WebP 动画",
         "准备透明动画 WebP", "1. 打开\n2. 播放/暂停",
         "动画/透明正确；帧序正确", "anim.webp", "自动"),
    case("TC-VIEW-008", "查看/导航", "FR-VIEW-005", "P1", "功能", "TIFF 多页",
         "准备 3 页 TIFF", "1. 打开\n2. 下一页/上一页/跳页",
         "页码正确；每页尺寸/内容正确", "multipage.tif", "自动"),
    case("TC-VIEW-009", "查看/导航", "FR-VIEW-005", "P1", "功能", "ICO 多尺寸",
         "准备含 16/32/256 的 ICO", "1. 打开\n2. 切换尺寸",
         "可选尺寸；显示清晰；无拉伸错误", "multi.ico", "手工"),
    case("TC-VIEW-010", "查看/导航", "FR-VIEW-006", "P0", "性能", "快速切换 20 张",
         "20 张 24MP 图片", "1. 连续按下一页 20 次\n2. 观察",
         "不卡死；旧请求取消；内存不持续上涨", "20×24MP", "自动"),
    case("TC-VIEW-011", "查看/导航", "FR-VIEW-008", "P2", "功能", "全屏/幻灯片",
         "打开 5 张图片", "1. F11\n2. 启动幻灯片\n3. Esc",
         "控制条自动隐藏；间隔可设；Esc 退出", "5 images", "手工"),
    case("TC-VIEW-012", "查看/导航", "FR-VIEW-010", "P1", "性能", "100MP 大图",
         "准备 10000×10000 JPEG", "1. 打开\n2. 观察提示/缩放",
         "降采样预览；提示；不崩溃；可取消全分辨率", "100mp.jpg", "自动"),

    # META
    case("TC-META-001", "元数据", "FR-META-001/002", "P0", "功能", "查看 EXIF",
         "准备含完整 EXIF 的 JPEG", "1. 打开\n2. 查看信息 Tab",
         "相机/镜头/曝光/ISO/时间正确；可折叠", "exif_full.jpg", "自动"),
    case("TC-META-002", "元数据", "FR-META-002", "P0", "功能", "EXIF 方向 1–8",
         "准备 8 个方向样本", "1. 逐个打开\n2. 对比预期方向",
         "显示方向正确；信息标注方向；无二次旋转", "orientation/*.jpg", "自动"),
    case("TC-META-003", "元数据", "FR-META-003", "P0", "功能", "ICC 显示",
         "sRGB/AdobeRGB/无 ICC 样本", "1. 打开各样本\n2. 查看色彩信息",
         "名称/是否 sRGB 正确；无 ICC 明确显示", "icc/*.jpg", "自动"),
    case("TC-META-004", "元数据", "FR-META-002", "P1", "隐私", "GPS 展示",
         "含 GPS 的 JPEG", "1. 打开\n2. 展开 GPS",
         "折叠显示；标记含位置信息；可复制", "gps.jpg", "手工"),
    case("TC-META-005", "元数据", "FR-META-004", "P2", "功能", "XMP/IPTC 查看",
         "含 XMP/IPTC 的 JPEG", "1. 打开\n2. 查看标题/作者/版权",
         "字段正确；超长字段可滚动", "xmp_iptc.jpg", "自动"),
    case("TC-META-006", "元数据", "FR-META-003", "P1", "异常", "损坏 EXIF/ICC",
         "构造坏 ICC/EXIF 样本", "1. 打开\n2. 查看提示/转换",
         "不崩溃；AMP-1011；按 sRGB 处理；可继续", "bad_icc.jpg", "自动"),

    # CONV
    case("TC-CONV-001", "转换", "FR-CONV-001", "P0", "功能", "JPEG→PNG",
         "打开 JPEG", "1. 选 PNG\n2. 转换\n3. 打开输出",
         "尺寸/颜色正确；PNG 可打开；报告成功", "photo.jpg", "自动"),
    case("TC-CONV-002", "转换", "FR-CONV-009", "P0", "功能", "PNG→JPEG（Alpha）",
         "透明 PNG", "1. 选 JPEG\n2. 观察提示\n3. 转换",
         "白底合成；无黑边；UI 提前提示", "alpha.png", "自动"),
    case("TC-CONV-003", "转换", "FR-CONV-009", "P0", "功能", "WebP→PNG（Alpha）",
         "透明 WebP", "1. 选 PNG\n2. 转换",
         "Alpha 保留；边缘正确；无黑边", "alpha.webp", "自动"),
    case("TC-CONV-004", "转换", "FR-CONV-018", "P0", "功能", "TIFF 多页→JPEG",
         "3 页 TIFF", "1. 选 JPEG\n2. 默认/当前页/全部页",
         "默认首帧；选项生效；输出可打开", "multipage.tif", "自动"),
    case("TC-CONV-005", "转换", "FR-CONV-018", "P1", "功能", "GIF→PNG",
         "动画 GIF", "1. 选 PNG\n2. 转换",
         "首帧输出；UI 提示“动图只取首帧”", "anim.gif", "自动"),
    case("TC-CONV-006", "转换", "FR-CONV-018", "P1", "功能", "ICO→PNG",
         "多尺寸 ICO", "1. 选 PNG\n2. 选尺寸\n3. 转换",
         "指定尺寸输出；Alpha 正确", "multi.ico", "自动"),
    case("TC-CONV-007", "转换", "FR-CONV-005", "P1", "功能", "SVG→PNG",
         "简单 SVG（渐变/文字）", "1. 选 PNG\n2. 指定 1024×1024\n3. 转换",
         "栅格化正确；透明正确；文字可读", "logo.svg", "自动"),
    case("TC-CONV-008", "转换", "FR-CONV-001", "P0", "功能", "BMP→WebP",
         "24/32-bit BMP", "1. 选 WebP\n2. q80\n3. 转换",
         "成功；颜色正确；体积合理", "test.bmp", "自动"),
    case("TC-CONV-009", "转换", "FR-CONV-001", "P1", "功能", "TGA→PNG",
         "带 Alpha TGA", "1. 选 PNG\n2. 转换",
         "成功；Alpha 正确", "test.tga", "自动"),
    case("TC-CONV-010", "转换", "FR-CONV-001", "P1", "功能", "PPM→JPEG",
         "P6 PPM", "1. 选 JPEG\n2. 转换",
         "成功；尺寸/颜色正确", "test.ppm", "自动"),
    case("TC-CONV-011", "转换", "FR-CONV-004", "P0", "功能", "JPEG 质量 1/50/85/100",
         "打开 12MP JPEG", "1. 分别转换 q1/50/85/100\n2. 比较体积/质量",
         "体积/质量单调；无崩溃；q100 可打开", "photo.jpg", "自动"),
    case("TC-CONV-012", "转换", "FR-CONV-004", "P0", "功能", "PNG 压缩 0/6/9",
         "打开 PNG", "1. 分别压缩 0/6/9\n2. 像素对比",
         "体积变化；像素无损；可打开", "test.png", "自动"),
    case("TC-CONV-013", "转换", "FR-CONV-004", "P1", "功能", "WebP 质量/无损",
         "打开照片/图形", "1. q50/q80/无损\n2. 比较",
         "体积/质量符合预期；无损像素一致", "photo/graphic", "自动"),
    case("TC-CONV-014", "转换", "FR-CONV-005", "P0", "功能", "按宽/高/长边/百分比",
         "4000×3000 图片", "1. 分别设 1920 宽/1080 高/长边 1920/50%\n2. 转换",
         "比例正确；取整合理；输出尺寸符合", "photo.jpg", "自动"),
    case("TC-CONV-015", "转换", "FR-CONV-005", "P0", "功能", "不放大",
         "1000×800 图片", "1. 设 2000 宽\n2. 保持“不放大”\n3. 转换",
         "输出 1000×800；UI 提示", "small.jpg", "自动"),
    case("TC-CONV-016", "转换", "FR-CONV-008", "P0", "功能", "保留元数据",
         "含 EXIF/ICC 的 JPEG", "1. 选保留安全子集\n2. 转 JPEG\n3. 读回",
         "相机/时间/ICC 保留；方向正确；无重复旋转", "exif_full.jpg", "自动"),
    case("TC-CONV-017", "转换", "FR-CONV-008", "P1", "隐私", "清除 GPS/元数据",
         "含 GPS/作者/版权", "1. 选 PrivacyClean\n2. 转换\n3. 读回",
         "GPS/序列号移除；版权按策略；报告标注", "gps.jpg", "自动"),
    case("TC-CONV-018", "转换", "FR-CONV-007", "P1", "功能", "ICC 保留/转 sRGB",
         "AdobeRGB JPEG", "1. 保留 ICC 转 TIFF\n2. 转 sRGB 转 JPEG\n3. 测色",
         "保留时 ICC 正确；转 sRGB 后 ΔE 达标", "adobe.jpg", "自动"),
    case("TC-CONV-019", "转换", "FR-CONV-010", "P0", "功能", "命名模板",
         "3 张图片", "1. 设 {name}_{width}\n2. 转换\n3. 检查文件名",
         "输出名符合；非法 token 提前报错；预览正确", "{name}_{width}", "自动"),
    case("TC-CONV-020", "转换", "FR-CONV-011", "P0", "功能", "冲突跳过/覆盖/重命名",
         "输出目录已有同名文件", "1. 分别选 skip/overwrite/rename\n2. 转换",
         "行为正确；无数据丢失；覆盖有确认", "exists.jpg", "自动"),
    case("TC-CONV-021", "转换", "FR-CONV-011", "P1", "异常", "只读/无权限目录",
         "只读目录/受限用户", "1. 选择输出目录\n2. 转换",
         "AMP-4001；不崩溃；可换目录；临时文件清理", "readonly/", "手工"),
    case("TC-CONV-022", "转换", "FR-CONV-011", "P1", "异常", "磁盘满（模拟）",
         "小容量虚拟盘/配额", "1. 转换大图\n2. 观察",
         "AMP-1005；临时文件清理；源文件不变", "small disk", "手工"),
    case("TC-CONV-023", "转换", "FR-QUEUE-003", "P0", "功能", "取消单图",
         "转换 100MP 图片", "1. 开始\n2. 立即取消",
         "≤500ms 状态变更；无半成品；临时文件清理", "100mp.png", "自动"),
    case("TC-CONV-024", "转换", "FR-CONV-014", "P0", "异常", "输出校验失败（注入）",
         "注入校验失败/截断输出", "1. 转换\n2. 观察",
         "AMP-1014；不静默成功；删除坏输出", "fault injection", "自动"),
    case("TC-CONV-025", "转换", "FR-CONV-011", "P1", "安全", "源=输出目录",
         "输出目录与输入相同", "1. 设相同目录\n2. 转换",
         "默认不覆盖源；提示改名/换目录", "same dir", "自动"),

    # QUEUE
    case("TC-QUEUE-001", "队列", "FR-QUEUE-001", "P0", "功能", "添加/删除/清空",
         "队列为空", "1. 添加 10 项\n2. 删除 2 项\n3. 清空",
         "列表正确；计数正确；清空有确认", "10 files", "自动"),
    case("TC-QUEUE-002", "队列", "FR-QUEUE-002", "P0", "性能", "进度/ETA",
         "批量 20 张", "1. 开始\n2. 观察进度/ETA",
         "更新 ≥4Hz；不卡 UI；ETA 合理", "20 files", "自动"),
    case("TC-QUEUE-003", "队列", "FR-QUEUE-003", "P0", "功能", "取消全部",
         "批量运行中", "1. 点取消\n2. 确认",
         "待执行立即取消；运行中阶段边界停止；无半成品", "50 files", "自动"),
    case("TC-QUEUE-004", "队列", "FR-QUEUE-003", "P1", "功能", "暂停/继续",
         "批量运行中", "1. 暂停\n2. 继续",
         "未开始暂停；运行中完成当前；继续生效", "50 files", "自动"),
    case("TC-QUEUE-005", "队列", "FR-QUEUE-005", "P0", "功能", "部分失败",
         "100 张中 2 张损坏", "1. 批量\n2. 查看结果",
         "98 成功；2 失败；可重试失败项", "98 good + 2 bad", "自动"),
    case("TC-QUEUE-006", "队列", "FR-QUEUE-006", "P1", "功能", "导出 CSV/JSON",
         "完成批量", "1. 导出 CSV\n2. 导出 JSON\n3. 打开",
         "字段完整；编码正确；可被 Excel/JSON 解析", "report", "自动"),
    case("TC-QUEUE-007", "队列", "FR-QUEUE-001", "P1", "性能", "10,000 项队列",
         "生成 10k 输入", "1. 添加\n2. 滚动/取消/清空",
         "可操作；不冻结；内存可控", "10k entries", "自动"),
    case("TC-QUEUE-008", "队列", "FR-QUEUE-007", "P2", "可靠性", "异常退出恢复",
         "队列运行中杀进程", "1. 重启\n2. 查看队列",
         "恢复列表/标记中断；不重复成功项", "queue state", "手工"),

    # CLI
    case("TC-CLI-001", "CLI", "FR-CLI-001", "P0", "功能", "单文件转换",
         "安装 CLI", "1. convert in.jpg --to png --out out\n2. echo $?",
         "输出正确；退出码 0", "in.jpg", "自动"),
    case("TC-CLI-002", "CLI", "FR-CLI-001", "P0", "功能", "批量/递归",
         "目录含子目录", "1. convert dir --recursive --to webp --out out\n2. 检查",
         "全部处理；目录结构/命名正确", "dir/", "自动"),
    case("TC-CLI-003", "CLI", "FR-CLI-004", "P0", "功能", "部分失败退出码",
         "1 好 + 1 坏", "1. 批量\n2. 查看退出码/报告",
         "退出码 1；报告含失败错误", "good+bad", "自动"),
    case("TC-CLI-004", "CLI", "FR-CLI-004", "P0", "异常", "参数错误",
         "无 --to / 非法值", "1. 运行\n2. 查看输出",
         "退出码 2；帮助/错误清晰；不写文件", "invalid args", "自动"),
    case("TC-CLI-005", "CLI", "FR-CLI-005", "P1", "功能", "dry-run",
         "有效输入", "1. --dry-run\n2. 检查文件系统",
         "不写文件；计划/命名/冲突正确", "dry run", "自动"),
    case("TC-CLI-006", "CLI", "FR-CLI-003", "P1", "功能", "--json",
         "单文件/批量", "1. --json\n2. 用 jq 解析",
         "stdout 合法 JSON；stderr 分离；字段稳定", "json output", "自动"),
    case("TC-CLI-007", "CLI", "FR-CLI-007", "P1", "性能", "--jobs 1/4/8",
         "100 张批量", "1. 分别 jobs 1/4/8\n2. 比较结果/耗时",
         "结果一致；并发生效；无竞态", "100 files", "自动"),
    case("TC-CLI-008", "CLI", "FR-CLI-008", "P1", "兼容", "无显示环境",
         "Linux headless/SSH", "1. 运行 convert\n2. 检查",
         "正常运行；不依赖 QtWidgets/X11", "headless", "自动"),

    # UI
    case("TC-UI-001", "UI/UX", "NFR-USA-002", "P0", "无障碍", "键盘完成单图转换",
         "仅键盘", "1. Ctrl+O 打开\n2. Tab 到格式/质量\n3. Ctrl+Enter\n4. 确认输出",
         "全程无需鼠标；焦点可见；成功提示", "keyboard only", "手工"),
    case("TC-UI-002", "UI/UX", "NFR-COMPAT-005", "P0", "兼容", "150% DPI",
         "Windows 150% 缩放", "1. 启动\n2. 打开图片/批量对话框\n3. 检查",
         "不模糊/不截断；控件对齐；图标清晰", "150% DPI", "手工"),
    case("TC-UI-003", "UI/UX", "FR-SYS-003", "P1", "功能", "深色/浅色切换",
         "应用已启动", "1. 切换深色\n2. 切换浅色\n3. 重启",
         "即时生效；对比度达标；记住设置", "theme", "手工"),
    case("TC-UI-004", "UI/UX", "FR-SYS-002", "P1", "i18n", "中英文切换",
         "应用已启动", "1. 切英文\n2. 走查主要界面\n3. 切中文",
         "全部 M 文本翻译；布局不破；重启保持", "zh/en", "手工"),
    case("TC-UI-005", "UI/UX", "FR-VIEW-010", "P1", "功能", "空/加载/错误状态",
         "构造空目录/大图/损坏文件", "1. 分别触发\n2. 观察",
         "状态清晰；可恢复；无闪烁", "states", "手工"),
    case("TC-UI-006", "UI/UX", "FR-SYS-010", "P1", "兼容", "窗口状态/多屏",
         "双屏不同 DPI", "1. 移动窗口\n2. 重启\n3. 拔掉副屏",
         "位置/尺寸恢复；不越界；不模糊", "multi-monitor", "手工"),
    case("TC-UI-007", "UI/UX", "FR-CONV-012", "P1", "功能", "批量对话框三步",
         "选择 10 张", "1. 打开批量\n2. 输入/设置/确认\n3. 开始",
         "前后一致；校验生效；预估合理；可取消", "10 files", "手工"),
    case("TC-UI-008", "UI/UX", "NFR-USA-003", "P1", "无障碍", "焦点/屏幕阅读器",
         "NVDA/VoiceOver/Orca", "1. Tab 走查\n2. 读按钮/进度/错误",
         "名称/状态可读；焦点顺序合理；无陷阱", "screen reader", "手工"),

    # COMPAT
    case("TC-COMPAT-001", "兼容性", "NFR-COMPAT-001", "P0", "安装", "Win10/11 安装/运行/卸载",
         "干净 Win10/11 虚拟机", "1. 安装\n2. 启动/转换\n3. 卸载",
         "成功；无缺 DLL；卸载清理；无签名 + SHA-256 可校验", "installer.exe", "手工"),
    case("TC-COMPAT-002", "兼容性", "NFR-COMPAT-002", "P0", "安装", "macOS Intel/ARM",
         "macOS 13 Intel + macOS 14 ARM", "1. 打开 DMG\n2. 拖入 Applications\n3. 启动/转换",
         "原生运行；无签名 DMG + SHA-256（公证延期）", "dmg", "手工"),
    case("TC-COMPAT-003", "兼容性", "NFR-COMPAT-003", "P0", "兼容", "Ubuntu X11/Wayland",
         "Ubuntu 20.04/22.04", "1. 启动\n2. 转换\n3. 退出",
         "两种会话均可；无缺库；缩放可接受", "AppImage", "手工"),
    case("TC-COMPAT-004", "兼容性", "NFR-COMPAT-003", "P1", "兼容", "Fedora",
         "Fedora 38/40", "1. 启动\n2. 转换",
         "正常运行；无 glibc/库冲突", "AppImage", "手工"),
    case("TC-COMPAT-005", "兼容性", "NFR-COMPAT-004", "P1", "兼容", "SMB/NFS 网络盘",
         "挂载网络盘", "1. 打开/转换/输出\n2. 断网",
         "正常或清晰错误；不崩溃；不丢源", "network share", "手工"),
    case("TC-COMPAT-006", "兼容性", "NFR-COMPAT-004", "P1", "兼容", "只读/FAT32/exFAT",
         "只读目录/U 盘", "1. 读取\n2. 输出",
         "读取正常；写入错误清晰；FAT32 4GB 限制提示", "removable", "手工"),
    case("TC-COMPAT-007", "兼容性", "NFR-COMPAT-005", "P2", "兼容", "混合 DPI 多屏",
         "4K + 1080p", "1. 跨屏拖动\n2. 打开对话框",
         "不模糊/不跳变；尺寸合理", "dual monitor", "手工"),

    # SEC
    case("TC-SEC-001", "安全", "NFR-SEC-002", "P0", "安全", "畸形语料批量打开",
         "malformed 语料 100+", "1. 批量打开\n2. 观察崩溃/挂起",
         "不崩溃/不挂起；错误可控；内存受控", "malformed/*", "自动"),
    case("TC-SEC-002", "安全", "NFR-SEC-002", "P0", "安全", "像素炸弹",
         "构造 60000×60000 头部", "1. 打开\n2. 观察内存/提示",
         "AMP-1003；不分配巨内存；可继续", "pixel_bomb.png", "自动"),
    case("TC-SEC-003", "安全", "NFR-SEC-004", "P0", "安全", "命名模板路径穿越",
         "模板 ../../x", "1. 输入模板\n2. 转换",
         "拒绝/清洗；不写出目标目录", "../../evil", "自动"),
    case("TC-SEC-004", "安全", "NFR-SEC-004", "P0", "安全", "输出目录符号链接",
         "输出目录/文件为 symlink", "1. 转换\n2. 检查目标",
         "不跟随逃逸；拒绝/提示", "symlink", "自动"),
    case("TC-SEC-005", "安全", "NFR-SEC-003", "P0", "安全", "插件路径劫持",
         "用户目录放置假 Qt 插件", "1. 启动\n2. 检查加载模块",
         "只加载应用目录插件；不加载用户插件", "fake plugin", "手工"),
    case("TC-SEC-006", "安全", "NFR-SEC-001", "P1", "安全", "默认无网络",
         "Wireshark/Process Monitor", "1. 启动/转换/退出\n2. 观察连接",
         "默认无出站连接；更新检查需显式触发", "network monitor", "手工"),
    case("TC-SEC-007", "安全", "NFR-SEC-005", "P0", "安装", "无签名发布校验（签名延期）",
         "发布候选包", "1. 校验 SHA-256\n2. 未来启用时 signtool/codesign/spctl",
         "当前 SHA-256 可验证；未来签名/公证通过", "release artifacts", "自动"),
    case("TC-SEC-008", "安全", "NFR-SEC-009", "P1", "安全", "fuzz 24h",
         "libFuzzer 目标", "1. 跑 24h\n2. 归档崩溃",
         "无未处理崩溃；崩溃可复现/修复", "corpus", "自动"),

    # PERF
    case("TC-PERF-001", "性能", "NFR-PERF-001", "P0", "性能", "冷启动",
         "参考机 A；重启/清缓存", "1. 启动 5 次\n2. 记录到可交互",
         "p95 ≤1.5s；无首屏闪烁", "app", "自动"),
    case("TC-PERF-002", "性能", "NFR-PERF-002", "P0", "性能", "24MP JPEG 预览",
         "24MP JPEG；参考机 A", "1. 打开 5 次\n2. 记录首帧",
         "p95 ≤500ms；显示正确", "24mp.jpg", "自动"),
    case("TC-PERF-003", "性能", "NFR-PERF-003", "P0", "性能", "24MP 全解码",
         "24MP JPEG", "1. 切 1:1\n2. 记录",
         "p95 ≤1.5s；内存峰值达标", "24mp.jpg", "自动"),
    case("TC-PERF-004", "性能", "NFR-PERF-004", "P1", "性能", "100 缩略图",
         "100 张 12MP", "1. 打开文件夹\n2. 滚动到底",
         "≤8s（4 线程）；不卡 UI", "100 images", "自动"),
    case("TC-PERF-005", "性能", "NFR-PERF-005", "P0", "性能", "100×12MP JPEG→WebP",
         "100 张；参考机 C", "1. 批量 q80\n2. 记录墙钟/成功率",
         "≤60s；成功率 100%；无 OOM", "100×12MP", "自动"),
    case("TC-PERF-006", "性能", "NFR-PERF-007", "P0", "性能", "内存峰值",
         "24MP 单图/批量", "1. 监控 RSS\n2. 记录峰值",
         "单图 ≤350MB；批量 ≤1.5GB", "memory", "自动"),
    case("TC-PERF-007", "性能", "NFR-PERF-010", "P1", "性能", "取消延迟",
         "转换 100MP", "1. 取消\n2. 记录状态变更",
         "≤500ms（阶段边界）；UI 显示正在停止", "100mp", "自动"),
    case("TC-PERF-008", "性能", "NFR-REL-006", "P1", "可靠性", "8h soak",
         "批量循环 8h", "1. 运行\n2. 监控内存/句柄/崩溃",
         "无泄漏/崩溃；成功率 ≥99.9%", "soak", "自动"),

    # REL
    case("TC-REL-001", "可靠性", "NFR-REL-003", "P0", "可靠性", "转换中途杀进程",
         "转换中", "1. kill -9/任务管理器结束\n2. 检查输出",
         "无半成品；临时文件清理；源不变", "kill", "手工"),
    case("TC-REL-002", "可靠性", "NFR-REL-001", "P0", "可靠性", "1000 次连续转换",
         "1000 张混合格式", "1. 批量\n2. 统计",
         "成功率 ≥99.9%；无泄漏/崩溃", "1000 files", "自动"),
    case("TC-REL-003", "可靠性", "NFR-REL-006", "P0", "可靠性", "并发 4/8",
         "4/8 并发批量", "1. 运行\n2. 对比结果",
         "结果正确；无竞态；内存受控", "concurrency", "自动"),
    case("TC-REL-004", "可靠性", "NFR-REL-005", "P1", "可靠性", "设置/队列损坏",
         "破坏 settings/queue JSON", "1. 启动\n2. 观察",
         "回退默认；备份损坏文件；不阻止启动", "corrupt config", "自动"),
    case("TC-REL-005", "可靠性", "FR-SYS-006", "P1", "可靠性", "日志轮转",
         "产生 >30MB 日志", "1. 运行\n2. 检查 logs",
         "5×5MB 轮转；关键错误不丢", "logs", "自动"),
    case("TC-REL-006", "可靠性", "NFR-REL-003", "P1", "可靠性", "磁盘拔插/网络断",
         "输出到 U 盘/网络盘", "1. 转换中拔出/断网\n2. 观察",
         "错误可控；不崩溃；临时文件清理", "disconnect", "手工"),

    # VECTOR
    case("TC-VEC-001", "矢量", "FR-VEC-001/002", "P0", "功能", "打开 SVG",
         "准备含 viewBox 的 SVG", "1. 打开 SVG\n2. 查看信息面板/画布",
         "显示正确；viewBox/固有尺寸正确；透明棋盘", "logo.svg", "自动"),
    case("TC-VEC-002", "矢量", "FR-VEC-003", "P0", "功能", "SVG 缩放 400%",
         "打开 SVG", "1. 放大到 400%\n2. 观察清晰度/耗时",
         "按屏幕像素重渲染；无马赛克；≤120ms", "logo.svg", "手工"),
    case("TC-VEC-003", "矢量", "FR-VEC-004/005", "P0", "功能", "SVG→PNG 1024×1024",
         "打开 SVG；选 PNG", "1. 输入 1024×1024\n2. 转换\n3. 检查尺寸/透明",
         "输出精确 1024×1024；Alpha 正确；按目标像素渲染", "logo.svg", "自动"),
    case("TC-VEC-004", "矢量", "FR-VEC-006", "P0", "功能", "SVG→WebP/PNG 透明",
         "透明 SVG", "1. 转 PNG/WebP\n2. 检查 Alpha",
         "透明保留；边缘无黑边", "alpha.svg", "自动"),
    case("TC-VEC-005", "矢量", "FR-VEC-006", "P1", "功能", "SVG→JPEG 背景",
         "透明 SVG", "1. 选 JPEG\n2. 设背景色\n3. 转换",
         "背景色正确；无透明残留；UI 提前提示", "alpha.svg", "自动"),
    case("TC-VEC-006", "矢量", "FR-VEC-012", "P1", "功能", "SVGZ 解压/渲染",
         "准备 SVGZ + 超大解压比样本", "1. 打开/转换\n2. 观察限制",
         "正常 SVGZ 可读；炸弹拒绝 AMP-1102", "logo.svgz", "自动"),
    case("TC-VEC-007", "矢量", "FR-VEC-010", "P1", "功能", "复杂 SVG 特性",
         "含 CSS/滤镜/文本/外部图片的 SVG", "1. 打开/转换\n2. 查看警告/差异",
         "尽力渲染；警告 AMP-1103；不崩溃", "complex.svg", "自动"),
    case("TC-VEC-008", "矢量", "FR-VEC-008", "P0", "功能", "光栅→矢量",
         "打开 PNG", "1. 查看输出格式列表\n2. CLI 指定 SVG",
         "UI 无矢量输出；CLI 报错说明", "photo.png", "自动"),
    case("TC-VEC-009", "矢量", "FR-VEC-007", "P0", "功能", "批量 SVG 长边 512",
         "20 个不同尺寸 SVG", "1. 批量转 PNG 长边 512\n2. 检查",
         "每文件尺寸正确；队列/报告完整", "icons/*.svg", "自动"),
    case("TC-VEC-010", "矢量", "FR-VEC-009", "P0", "安全", "恶意 SVG",
         "XXE/脚本/外部 URL/事件属性样本", "1. 打开/转换\n2. 监控网络/文件",
         "拒绝/不执行；无网络；不崩溃；错误可解释", "malicious.svg", "自动"),
    case("TC-VEC-011", "矢量", "FR-VEC-004", "P1", "安全", "超大 width/height",
         "SVG width=50000 height=50000", "1. 打开/转 500MP\n2. 观察",
         "AMP-1102；不 OOM；不卡死", "huge.svg", "自动"),
    case("TC-VEC-012", "矢量", "FR-VEC-011", "P2", "功能", "高保真后端",
         "构建 resvg/librsvg 版本", "1. 开后端\n2. 渲染复杂样例\n3. 回退 QtSvg",
         "差异缩小；可回退；包体/许可记录", "complex.svg", "手工"),

    # LICENSE / BUILD GATE
    case("TC-LIC-001", "构建/许可", "FR-LIC-001/007", "P0", "构建", "standard 查看 HEIC",
         "standard 构建", "1. 打开 HEIC\n2. 查看格式列表/提示",
         "不可用；解释“构建时启用”；无崩溃", "test.heic", "自动"),
    case("TC-LIC-002", "构建/许可", "FR-LIC-007", "P1", "构建", "full 开 HEIF 读",
         "full 构建，开 HEIF", "1. 打开 HEIC\n2. 查看 UI 标记",
         "可读；标记专利风险；构建配置正确", "test.heic", "手工"),
    case("TC-LIC-003", "构建/许可", "FR-LIC-008", "P1", "构建", "full 开 HEIC 写",
         "full 构建 + 编码器", "1. 转 HEIC\n2. 检查输出/配置",
         "可写（若编码器可用）；输出可读；构建配置/SBOM 存在", "test.png", "手工"),
    case("TC-LIC-004", "构建/许可", "FR-LIC-003/005", "P0", "功能", "formats --json",
         "各构建", "1. 运行 formats --json\n2. 检查字段",
         "compiled/enabled/patentRisk/reason/buildProfile 正确", "formats.json", "自动"),
    case("TC-LIC-005", "构建/许可", "FR-LIC-004", "P0", "UI", "UI 专利风险徽标",
         "standard/full", "1. 打开格式下拉\n2. 查看禁用项",
         "徽标/原因正确；无“强制启用”", "UI", "手工"),
    case("TC-LIC-006", "构建/许可", "FR-LIC-006", "P0", "异常", "指定未编译 HEIC",
         "standard 构建", "1. CLI 指定 --to heic\n2. 查看退出码",
         "AMP-1201；不静默替换；说明构建选项", "in.png", "自动"),
    case("TC-LIC-007", "构建/许可", "FR-LIC-011", "P0", "构建", "standard 符号扫描",
         "standard 产物", "1. nm/strings/插件扫描\n2. 检查 UI 入口",
         "无 HEIC/HEVC 符号/插件/UI 项", "artifacts", "自动"),
    case("TC-LIC-008", "构建/许可", "FR-LIC-009 / NFR-LEGAL-002/003", "P0", "合规", "关于/SBOM/notices",
         "发布候选", "1. 打开关于\n2. 检查 SBOM/notices/Qt 源码方式",
         "GPLv3 许可证/CLA/SBOM/Qt LGPL 信息完整", "release", "手工"),
    case("TC-LIC-009", "构建/许可", "FR-LIC-012", "P1", "构建", "full 构建配置",
         "full 构建", "1. 检查 CMake 配置/SBOM\n2. 运行 formats",
         "AMICKPIC_ENABLE_ALL_CODECS 生效；SBOM 完整", "full build", "自动"),
    case("TC-LIC-010", "构建/许可", "FR-LIC-013 / NFR-LEGAL-001", "P0", "合规", "GPL 开关/依赖审计",
         "standard + full 构建", "1. 扫描许可证\n2. 检查 GPL/AGPL 标识",
         "standard 无 GPL；full GPL 标识清晰；可选模块隔离", "SBOM", "自动"),
]


def style_header(ws, ncols, height=30):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = Font(name="Microsoft YaHei", size=10, bold=True, color=WHITE)
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER_ALL
    ws.row_dimensions[1].height = height


def build():
    wb = Workbook()

    # ---------------- 说明 ----------------
    ws = wb.active
    ws.title = "说明"
    ws.sheet_view.showGridLines = False
    ws.merge_cells("A1:H1")
    c = ws["A1"]
    c.value = "Amick Pic 测试用例与追踪表"
    c.font = Font(name="Microsoft YaHei", size=20, bold=True, color=NAVY)
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 40

    ws.merge_cells("A2:H2")
    c = ws["A2"]
    c.value = "v1.1 · 2026-12-15 · GPLv3+CLA/无签名发布 · 配套 06-测试计划与测试用例"
    c.font = Font(name="Microsoft YaHei", size=10, color="5B6573")

    meta = [
        ("文档编号", "AMP-TST-006-X"),
        ("适用范围", "v1.0 功能/性能/安全/兼容/矢量/构建门控/无障碍测试"),
        ("用例总数", f"{len(CASES)}"),
        ("构建预设", "standard / full / custom；用例中标注适用构建"),
        ("使用方式", "按“测试用例”表执行；在“执行状态”列选择状态；失败时填缺陷 ID。"),
    ]
    r = 4
    for k, v in meta:
        ws.cell(row=r, column=1, value=k).font = Font(name="Microsoft YaHei", size=10, bold=True, color=NAVY)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
        ws.cell(row=r, column=2, value=v).font = Font(name="Microsoft YaHei", size=10, color="1F2328")
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="优先级").font = Font(name="Microsoft YaHei", size=11, bold=True, color=BLUE)
    r += 1
    for k, v, fill in [
        ("P0", "阻塞发布：崩溃/数据丢失/安全/核心功能不可用", RED),
        ("P1", "严重：核心功能受损，必须修复", ORANGE),
        ("P2", "一般：有规避方案，可排期", YELLOW),
    ]:
        ws.cell(row=r, column=1, value=k).font = Font(name="Microsoft YaHei", size=10, bold=True)
        ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=fill)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
        ws.cell(row=r, column=2, value=v).font = Font(name="Microsoft YaHei", size=10)
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="执行状态").font = Font(name="Microsoft YaHei", size=11, bold=True, color=BLUE)
    r += 1
    for k, v, fill in [
        ("未执行", "默认状态", "F4F6F8"),
        ("通过", "结果符合预期", GREEN),
        ("失败", "与预期不符，需缺陷单", RED),
        ("阻塞", "环境/依赖/前置未满足", "E9ECEF"),
        ("跳过", "本期不执行/不适用", "F4F6F8"),
    ]:
        ws.cell(row=r, column=1, value=k).font = Font(name="Microsoft YaHei", size=10, bold=True)
        ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=fill)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
        ws.cell(row=r, column=2, value=v).font = Font(name="Microsoft YaHei", size=10)
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="统计").font = Font(name="Microsoft YaHei", size=11, bold=True, color=BLUE)
    r += 1
    stats = [
        ("用例总数", f'=COUNTA(\'测试用例\'!A2:A{len(CASES)+1})'),
        ("P0", f'=COUNTIF(\'测试用例\'!D2:D{len(CASES)+1},"P0")'),
        ("P1", f'=COUNTIF(\'测试用例\'!D2:D{len(CASES)+1},"P1")'),
        ("P2", f'=COUNTIF(\'测试用例\'!D2:D{len(CASES)+1},"P2")'),
        ("通过", f'=COUNTIF(\'测试用例\'!L2:L{len(CASES)+1},"通过")'),
        ("失败", f'=COUNTIF(\'测试用例\'!L2:L{len(CASES)+1},"失败")'),
        ("未执行", f'=COUNTIF(\'测试用例\'!L2:L{len(CASES)+1},"未执行")'),
        ("通过率（已执行）", f'=IFERROR(COUNTIF(\'测试用例\'!L2:L{len(CASES)+1},"通过")/(COUNTA(\'测试用例\'!L2:L{len(CASES)+1})-COUNTIF(\'测试用例\'!L2:L{len(CASES)+1},"未执行")),0)'),
    ]
    for k, formula in stats:
        ws.cell(row=r, column=1, value=k).font = Font(name="Microsoft YaHei", size=10, bold=True)
        c = ws.cell(row=r, column=2, value=formula)
        c.font = Font(name="Microsoft YaHei", size=10)
        c.alignment = Alignment(horizontal="left")
        if "率" in k:
            c.number_format = "0.0%"
        r += 1

    ws.column_dimensions["A"].width = 16
    for col in "BCDEFGH":
        ws.column_dimensions[col].width = 14

    # ---------------- 测试用例 ----------------
    ws = wb.create_sheet("测试用例")
    headers = ["用例ID", "模块", "关联需求", "优先级", "类型", "标题", "前置条件", "测试步骤",
               "预期结果", "测试数据", "自动化", "执行状态", "缺陷ID", "备注"]
    ws.append(headers)
    for row in CASES:
        ws.append(row)
    style_header(ws, len(headers), height=34)
    widths = [14, 10, 14, 10, 8, 24, 24, 40, 40, 20, 10, 11, 10, 14]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=len(CASES) + 1, max_col=len(headers)):
        for cell in row:
            cell.font = Font(name="Microsoft YaHei", size=9)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER_ALL
        ws.row_dimensions[row[0].row].height = 52
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:N{len(CASES)+1}"

    # conditional formatting for priority
    ws.conditional_formatting.add(f"D2:D{len(CASES)+1}", CellIsRule(operator="equal", formula=['"P0"'], fill=PatternFill("solid", fgColor=RED)))
    ws.conditional_formatting.add(f"D2:D{len(CASES)+1}", CellIsRule(operator="equal", formula=['"P1"'], fill=PatternFill("solid", fgColor=ORANGE)))
    ws.conditional_formatting.add(f"D2:D{len(CASES)+1}", CellIsRule(operator="equal", formula=['"P2"'], fill=PatternFill("solid", fgColor=YELLOW)))
    ws.conditional_formatting.add(f"L2:L{len(CASES)+1}", CellIsRule(operator="equal", formula=['"通过"'], fill=PatternFill("solid", fgColor=GREEN)))
    ws.conditional_formatting.add(f"L2:L{len(CASES)+1}", CellIsRule(operator="equal", formula=['"失败"'], fill=PatternFill("solid", fgColor=RED)))

    dv = DataValidation(type="list", formula1='"未执行,通过,失败,阻塞,跳过"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add(f"L2:L{len(CASES)+1}")
    dv2 = DataValidation(type="list", formula1='"自动,手工,半自动"', allow_blank=False)
    ws.add_data_validation(dv2)
    dv2.add(f"K2:K{len(CASES)+1}")

    # ---------------- 格式矩阵 ----------------
    ws = wb.create_sheet("格式矩阵")
    with (ROOT / "docs" / "09-格式支持矩阵.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    for row in rows:
        ws.append(row)
    style_header(ws, len(rows[0]), height=45)
    widths = [14, 8, 22, 10, 15, 7, 7, 11, 11, 9, 12, 7, 7, 5, 18, 12, 32, 14, 24, 32]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=len(rows), max_col=len(rows[0])):
        for cell in row:
            cell.font = Font(name="Microsoft YaHei", size=9)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER_ALL
        ws.row_dimensions[row[0].row].height = 34
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:O{len(rows)}"

    # ---------------- 环境矩阵 ----------------
    ws = wb.create_sheet("环境矩阵")
    env_headers = ["平台", "版本", "架构", "用途", "优先级", "备注"]
    ws.append(env_headers)
    env = [
        ("Windows", "10 21H2", "x64", "基线功能/安装", "P0", "参考机 A"),
        ("Windows", "11 22H2/23H2", "x64", "高 DPI/深色/文件关联", "P0", "参考机 A"),
        ("macOS", "11 Big Sur", "x86_64", "最低支持", "P0", "Intel"),
        ("macOS", "13/14", "arm64", "Apple Silicon/无签名 DMG", "P0", "参考机 B"),
        ("macOS", "14", "x86_64", "Intel 兼容", "P1", "Intel"),
        ("Ubuntu", "20.04", "x86_64", "glibc 2.31 基线/X11", "P0", "AppImage"),
        ("Ubuntu", "22.04", "x86_64", "Wayland/X11", "P0", "AppImage"),
        ("Fedora", "38/40", "x86_64", "不同发行版", "P1", "AppImage"),
        ("显示器", "100/125/150/200%", "-", "HiDPI", "P0", "双屏混合 DPI"),
        ("文件系统", "NTFS/APFS/ext4", "-", "本地文件", "P0", "-"),
        ("文件系统", "SMB/NFS/FAT32/exFAT", "-", "网络/可移动", "P1", "只读/权限"),
        ("语言", "zh_CN/en_US", "-", "i18n", "P0", "Unicode/emoji/长路径"),
        ("构建", "standard", "-", "默认分发；无高风险 codec", "P0", "符号扫描"),
        ("构建", "full", "-", "全部 codec；构建者确认许可", "P1", "源码/开发者构建"),
        ("构建", "custom", "-", "逐项/AMICKPIC_ALLOW_GPL_DEPS", "P1", "GPL 标识"),
    ]
    for row in env:
        ws.append(row)
    style_header(ws, len(env_headers))
    for i, w in enumerate([12, 20, 10, 26, 8, 24], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=len(env) + 1, max_col=len(env_headers)):
        for cell in row:
            cell.font = Font(name="Microsoft YaHei", size=10)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER_ALL
    ws.freeze_panes = "A2"

    # ---------------- 风险清单 ----------------
    ws = wb.create_sheet("风险清单")
    risk_headers = ["ID", "风险", "概率", "影响", "评分", "触发信号", "缓解", "应急", "Owner"]
    ws.append(risk_headers)
    risks = [
        ("R-01", "HEIC/HEVC 专利/许可", 4, 5, "构建者/发行者未确认许可", "standard 默认关闭；full 构建者确认；编码器许可", "关闭 full 发布/换编码器", "法务/产品"),
        ("R-02", "开源许可/CLA/转闭源失败", 3, 5, "贡献者不签 CLA/依赖 GPL", "GPLv3+CLA；core 无 GPL；治理文档；法务复核", "保持全开源/调整商业许可", "法务/产品"),
        ("R-03", "SVG 保真度不足", 3, 4, "复杂样例差异大", "QtSvg 默认；明确限制；resvg/librsvg 可选", "加后端/降范围", "技术"),
        ("R-04", "SVG 安全漏洞", 3, 5, "XXE/SSRF/解压炸弹", "禁脚本/实体/外部资源；大小/像素限制；fuzz", "禁用 SVG/热修", "技术"),
        ("R-05", "macOS 分发/未来公证失败", 2, 4, "无签名安装体验/未来 notary 拒绝", "当前无签名 + SHA-256；未来 CI/最小 entitlements", "延期签名", "DevOps"),
        ("R-06", "Qt6 升级/LGPL 合规", 2, 4, "新 patch 回归/合规质疑", "锁 LTS；CI 回归；notices/源码；法务", "回退 patch/商业许可", "技术/法务"),
        ("R-07", "Linux glibc/Wayland 兼容", 3, 3, "干净机启动失败", "旧基线构建；AppImage；双协议测试", "降支持范围", "DevOps"),
        ("R-08", "大图/大 SVG OOM", 3, 4, "100MP/超大 SVG 失败", "PixelBudget；降采样/分块；64 位", "降上限", "技术"),
        ("R-09", "元数据/ICC 丢失", 4, 3, "用户样本偏色/丢 EXIF", "策略；golden；报告；libexif/lcms", "修 codec/加警告", "技术"),
        ("R-10", "范围蔓延（编辑/AI/云）", 4, 4, "新需求进 v1.0", "MVP 边界；M2 冻结；变更单", "砍功能", "产品"),
        ("R-11", "解码器 CVE/恶意图片", 3, 5, "fuzz 崩溃/公告", "依赖更新；fuzz；像素限制；签名模块", "禁用格式/热修", "技术"),
        ("R-12", "性能不达标", 3, 3, "基准超目标 20%", "M0 基线；预览优先；矢量目标渲染", "调 NFR/优化", "技术"),
        ("R-13", "包体超目标", 3, 3, "安装包 >60MB", "裁剪翻译/插件；无双后端；实测", "放宽目标/分模块", "技术"),
        ("R-14", "CI Qt6/构建慢/不稳定", 2, 3, "构建 >60min/失败", "缓存；固定镜像；预编译", "自托管 runner", "DevOps"),
        ("R-15", "签名证书/Apple 账号延迟", 1, 4, "采购未完成", "当前暂不签名；未来采购", "延期签名", "财务/DevOps"),
        ("R-16", "团队 Qt6/矢量经验不足", 2, 3, "评审问题多", "培训；结对；规范", "外部顾问", "技术"),
        ("R-17", "构建预设泄漏", 3, 4, "standard 出现 HEIC 符号", "CMake 校验；符号扫描；UI 能力表", "阻断发布/重建", "技术/DevOps"),
        ("R-18", "估算过于乐观", 4, 3, "W5 进度 <70%", "20% 缓冲；燃尽；砍范围", "延期/加人", "项目"),
    ]
    for rid, name, p, i, trigger, mitigation, contingency, owner in risks:
        ws.append([rid, name, p, i, p * i, trigger, mitigation, contingency, owner])
    style_header(ws, len(risk_headers))
    for i, w in enumerate([8, 26, 6, 6, 6, 22, 36, 20, 12], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=len(risks) + 1, max_col=len(risk_headers)):
        for cell in row:
            cell.font = Font(name="Microsoft YaHei", size=9)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER_ALL
    ws.conditional_formatting.add(f"E2:E{len(risks)+1}", CellIsRule(operator="greaterThanOrEqual", formula=["15"], fill=PatternFill("solid", fgColor=RED)))
    ws.conditional_formatting.add(f"E2:E{len(risks)+1}", CellIsRule(operator="between", formula=["8", "14"], fill=PatternFill("solid", fgColor=ORANGE)))
    ws.freeze_panes = "A2"

    # ---------------- 追踪 ----------------
    ws = wb.create_sheet("追踪")
    with (ROOT / "docs" / "11-需求追踪矩阵.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    for row in rows:
        ws.append(row)
    style_header(ws, len(rows[0]))
    for i, w in enumerate([16, 40, 40, 36, 8], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=len(rows), max_col=5):
        for cell in row:
            cell.font = Font(name="Microsoft YaHei", size=9)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER_ALL
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:E{len(rows)}"

    # Sheet tab colors
    for name, color in [("说明", NAVY), ("测试用例", BLUE), ("格式矩阵", "1A7F37"),
                        ("环境矩阵", "B26A00"), ("风险清单", "CF222E"), ("追踪", "6E7781")]:
        wb[name].sheet_properties.tabColor = color

    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)
    print("saved", OUT, "cases", len(CASES))


if __name__ == "__main__":
    build()

