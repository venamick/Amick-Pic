# 贡献指南

感谢你愿意改进 Amick Pic。项目采用 **GPL-3.0-only**，贡献需签署 [CLA](CLA.md)
（企业贡献请使用 [CLA-CORPORATE.md](CLA-CORPORATE.md)）。

## 1. 参与方式

- **Bug**：使用 Issue 模板，附系统/Qt 版本、复现步骤、最小样本（可脱敏）。
- **功能/设计**：先开 Issue 讨论，重大变更走 `GOVERNANCE.md` 的 RFC/共识流程。
- **代码**：Fork → 分支 → PR；PR 描述中写明关联 Issue、测试和风险评估。
- **安全漏洞**：不要公开 Issue，按 [SECURITY.md](SECURITY.md) 私密报告。

## 2. 许可与 CLA

- 项目代码以 GPL-3.0-only 发布；见 [LICENSE](LICENSE)。
- 提交前须签署个人 CLA 或企业 CLA。PR 中的 `Signed-off-by` 用于证明贡献者
  有权提交，不代表替代 CLA。
- 请为新增源文件加入：
  ```cpp
  // SPDX-License-Identifier: GPL-3.0-only
  // Copyright (c) 2026 Amick Pic contributors
  ```
- 不要引入 GPL-incompatible 依赖；默认 `standard` 构建不得引入 GPL/AGPL
  依赖。GPL 依赖只允许通过 `AMICKPIC_ALLOW_GPL_DEPS=ON` 进入 `full`/`custom`。
- CLA 允许项目在新版本中使用双许可/商业许可，但不会改变已发布 GPLv3 版本的
  许可证；历史版本承诺见 README。

## 3. 开发环境

- **Qt 6.8 LTS only**；不提供 Qt5 支持。
- C++17；CMake 3.24+；建议 MSVC 2022 / Xcode 15+ / GCC 11+。
- 标准/完整构建预设：

  | 预设 | 主要选项 |
  |---|---|
  | `standard` | AVIF on；HEIC/HEIF/JXL/RAW/EXR off；GPL off；QtSvg |
  | `full` | 所有 codec on；GPL on；需构建者确认 GPL/专利 |
  | `custom` | 逐项 `AMICKPIC_ENABLE_*` / `AMICKPIC_ALLOW_GPL_DEPS` |

- 所有 PR 必须能在 Qt 6.8 下通过 CMake 配置；不要恢复 Qt5 兼容路径。

## 4. 代码与测试

- 遵循项目 clang-format/clang-tidy 配置；新增公共接口写 Doxygen 注释。
- 功能变更补单元/集成测试；性能相关变更补基准数据。
- 格式/矢量/安全代码需补对应样本和回归用例。
- 不要提交生成的 `m0/corpus`、`m0/work`、`m0/build-*`、`m0/vcpkg_installed`。
- 不在代码中写入真实用户图片、密钥、证书或个人信息。

## 5. Pull Request 检查表

- [ ] 已关联 Issue / 设计说明
- [ ] 已签署 CLA（个人或企业）
- [ ] 只使用 Qt6；没有恢复 Qt5 路径
- [ ] `standard` 构建不新增高风险/ GPL 依赖
- [ ] 已补测试/样本/基准（如适用）
- [ ] 已更新文档与 `docs/` 中的决策记录
- [ ] 未提交生成物/凭据/敏感数据
- [ ] 已运行相关 CI/本地验证

## 6. 评审与合并

- 至少 1 名维护者批准；重大变更按 [GOVERNANCE.md](GOVERNANCE.md) 处理。
- 维护者保持历史版本 GPLv3 不收回；新版本闭源/商业功能必须通过 CLA
  支持的双许可或独立模块路径，并经过法务审阅。
- 行为规范见 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
