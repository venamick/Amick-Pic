# Amick Pic 治理说明

版本 1.0 — 2026-12-15

## 1. 角色

| 角色 | 职责 |
|---|---|
| Maintainer | 合并、发布、路线图、安全响应、CLA/许可证记录 |
| Contributor | 提交代码/文档/测试；遵守 CLA 与行为规范 |
| Security contact | 接收私密漏洞报告、协调修复与披露 |
| Release manager | 版本号、构建预设、SBOM、发布说明、校验和 |

维护者数量建议 2–3 名；单人维护时需在 README/发布说明中注明。

## 2. 决策方式

- 日常变更：**lazy consensus**；Issue/PR 中无明确反对即可合并。
- 重大变更（许可证、公共 API、构建预设、依赖、破坏性格式策略）：RFC/Issue
  讨论，至少 2 名维护者同意；无法达成时走维护者投票。
- 安全/法律事项：维护者可暂停合并，先完成法务或安全审阅。
- 所有决定记录在 Issue/PR 或 `docs/` 决策记录中，避免只在聊天中决定。

## 3. 发布

- 版本号遵循 SemVer；每个 release 提供源码、构建配置、SBOM、校验和和变更说明。
- `standard` 是默认公开构建；`full`/`custom` 由构建者选择。`full` 使用 GPL
  codec（如 x265）和可能的专利风险 codec，构建者/发行者负责确认许可。
- **签名策略**：当前暂不签名；发布物按无签名方式处理，提供 SHA-256 校验和。
  未来启用签名/公证时，需要单独的发布流程和密钥管理。
- 发布前必须通过 `.github/workflows/m0.yml`（或等价 CI）和发布检查清单。
- **历史版本**：已发布 tag/源码保持 GPLv3，不删除、不改为闭源；新版本可以
  通过 CLA/双许可增加闭源功能。

## 4. 许可证与 CLA

- 项目代码：**GPL-3.0-only**；见 [LICENSE](LICENSE)。
- 贡献需签 [CLA](CLA.md) 或 [CLA-CORPORATE.md](CLA-CORPORATE.md)。
- CLA 仅授予项目再许可/商业分发所需的权利，不改变已发布版本许可证。
- 默认 core 依赖保持 GPL-free；GPL 依赖只进入 `full`/`custom`，以保留双许可空间。
- 新版本要增加闭源功能时，优先使用：
  1. CLA 支持的双许可/商业许可；或
  2. 独立进程/独立工具/清晰边界的闭源模块；
  并先完成法务审阅，不追溯影响旧版本。

## 5. 安全

- 漏洞按 [SECURITY.md](SECURITY.md) 私密报告；受支持版本为最新 v1.x。
- 发布前跑 ASan/UBSan、fuzz、依赖许可证/SBOM 检查。
- 无默认遥测；不收集用户图片内容。

## 6. 商标与 fork

- “Amick Pic”名称/Logo 和官方发布由项目维护者管理；详见 [TRADEMARK.md](TRADEMARK.md)。
- 允许 fork；fork 应明确标注“非官方”，不得暗示官方背书。
- 官方发布使用项目构建配置和校验和。

## 7. 行为规范

所有参与者遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。

## 8. 仓库设置（维护者执行）

- `main` 分支保护：禁止直接 push/force-push；PR 需至少 1 名维护者批准；必须通过 CI。
- 发布 tag 保护；release 由 release manager 创建。
- 启用 GitHub Security Advisories；Issue/PR 模板与 `CODE_OF_CONDUCT` 生效。
- CLA 通过 CLA Assistant 或维护者记录的签署流程执行；未签署不合并。
- 依赖更新/安全扫描走 PR，不在发布分支直接改依赖。

## 9. 变更

治理规则变更需公开 Issue/PR、至少 2 名维护者同意，并记录生效日期；不追溯
影响已发布版本的许可证。
