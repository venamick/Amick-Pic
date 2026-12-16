# Amick Pic 打包与发布

当前 M4 RC 范围：**Windows 无签名标准版**；macOS/Linux 的 Info.plist、.desktop、MIME 文件保留，但按负责人决定不执行构建/测试。

## 1. 构建预设

- 官方二进制：**仅 `standard`**。
- `full`（HEIC/HEIF、JXL、RAW、EXR、GPL）**不随官方二进制分发**；`full`/`custom` 仅源码构建。
- 当前**不签名、不公证**；发布物提供 SHA-256 校验和。

## 2. Windows 便携包

```powershell
cmake -S . -B build-product-standard -G "Visual Studio 17 2022" -A x64 `
  -DCMAKE_BUILD_TYPE=Release `
  -DCMAKE_PREFIX_PATH="C:/Qt/6.8.3/msvc2022_64;./m0/vcpkg_installed/x64-windows" `
  -DAMICKPIC_BUILD_PROFILE=standard
cmake --build build-product-standard --config Release --parallel 4

powershell -ExecutionPolicy Bypass -File packaging/windows/package.ps1 `
  -QtRoot m0/qt6/extract `
  -VcpkgBin m0/vcpkg_installed/x64-windows/bin
```

输出：

- `dist/AmickPic-0.1.0-win64/`：展开目录；
- `dist/AmickPic-0.1.0-win64-portable.zip`；
- `dist/SHA256SUMS.txt`；
- 如检测到 Inno Setup，则额外生成 `dist/AmickPic-0.1.0-win64-setup.exe`。

`package.ps1` 的 standard 分支只复制 standard 的 AV1/zlib 运行时链（`avif.dll`、`dav1d.dll`、`libyuv.dll`、`jpeg62.dll`、`zlib1.dll`），不会打包 full/GPL codec。

## 2.1 Full 开发者包（非官方）

```powershell
powershell -ExecutionPolicy Bypass -File packaging/windows/package.ps1 `
  -Profile full-dev `
  -QtRoot m0/qt6/extract `
  -VcpkgBin m0/vcpkg_installed/x64-windows/bin
```

输出 `AmickPic-0.1.0-win64-full-dev-portable.zip` / `...-full-dev-setup.exe`，校验和在 `dist/SHA256SUMS-full-dev.txt`。该包包含 HEIC/HEIF、x265、AVIF、JXL、RAW、EXR；**不随官方二进制分发**，见 [Full 构建打包说明](../docs/22-Full构建打包说明.md)。

## 3. Windows 安装包（Inno Setup，可选）

`packaging/windows/AmickPic.iss`：

- per-user 安装到 `%LOCALAPPDATA%\Programs\AmickPic`；
- 注册 `AmickPic.Image` ProgID 和常见扩展名的 `OpenWithProgids`；
- **不强制改默认打开方式**；
- 卸载清理注册表项；
- 不签名。

没有 Inno Setup 时仍可交付 portable zip；后续安装 Inno Setup 后运行 `package.ps1` 即可。

## 4. 文件关联

- Windows：Inno Setup 注册 HKCU ProgID/OpenWith；
- macOS：`packaging/macos/Info.plist` 提供 `CFBundleDocumentTypes`（未构建/未验证）；
- Linux：`packaging/linux/amickpic.desktop` + `amickpic-mime.xml`（未构建/未验证）。

## 5. 发布检查

- [ ] 只使用 `standard` 构建；
- [ ] 不包含 heif/x265/JXL/RAW/EXR 官方分发；
- [ ] `LICENSE`、`NOTICE` 在包内；
- [ ] SHA-256 文件生成；
- [ ] 发布说明标注 unsigned；
- [ ] 不把 `full` 产物放进 `dist`；
- [ ] macOS/Linux 包按当前决定不执行。
