# Amick Pic 0.1.0 Release Notes

Date: 2026-12-16
Build profile: **standard only**
Signing: **unsigned** (SHA-256 checksums provided)
Platform packaged: **Windows x64**
Status: M5 release candidate / pre-release; macOS/Linux packages and runtime tests are not part of this release.

## Highlights

- Qt 6.8.3 image viewer and converter.
- Open and view raster/SVG images in the GUI.
- Single conversion and batch conversion with progress/cancel.
- CLI: `formats`, `probe`, `presets`, `convert`, `batch`, `--version`.
- Standard build: AVIF read; JPEG/PNG/BMP/WebP/TIFF/ICO/Netpbm/XBM/XPM/WBMP/ICNS writes; SVG/SVGZ rasterization.
- JPEG EXIF preservation with orientation normalization; ICC preservation for JPEG/PNG.
- Batch report JSON/CSV; 100-image batch verified at 100/100 success.
- Per-user Windows installer and portable ZIP; optional OpenWith file associations.

## Artifacts

- `AmickPic-0.1.0-win64-portable.zip`
- `AmickPic-0.1.0-win64-setup.exe`
- `SHA256SUMS.txt` (authoritative checksums)

## Not included

- `full` codec build is **not distributed** with official binaries (HEIC/HEIF, JXL, RAW, EXR, GPL codecs).
- macOS/Linux packages are not built/tested for this release (CI configuration retained).
- No code signing/notarization.
- No auto-update, telemetry, cloud service, or image editing.

## Known issues

- Installer silent install/uninstall/file-association end-to-end verification was not completed in this environment.
- EXIF preservation is currently JPEG-only; XMP/IPTC and PNG/WebP EXIF are not preserved.
- GUI batch queue is not persistent and has no pause/resume.
- Recursive batch output is flat; relative directory structure is not retained.
- Some heavyweight performance/fuzz/soak tests are deferred by project decision.
