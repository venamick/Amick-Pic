# Third-Party Notices — Amick Pic 0.1.0 standard

This file covers the **standard official Windows build**. `full`/`custom` builds
may contain additional components (HEIC/HEIF, JXL, RAW, EXR, x265, etc.) and are
not part of the official binary release.

Amick Pic itself is licensed under **GPL-3.0-only**; see `LICENSE`.

## Direct runtime components

| Component | Version | License | Notes |
|---|---|---|---|
| Qt | 6.8.3 | LGPL-3.0-only (dynamic) | Core/Gui/Svg/Widgets/Network; Qt includes bundled third-party libraries with their own notices |
| libavif | 1.1.1 | BSD-2-Clause AND Apache-2.0 | AVIF decode |
| dav1d | 1.5.0 | BSD-2-Clause | AV1 decode |
| libyuv | 1896 | BSD-3-Clause | libavif dependency |
| libjpeg-turbo | 3.1.0 | BSD-3-Clause | libyuv dependency |
| zlib | 1.3.1 | Zlib | SVGZ / PNG/JPEG support |
| Microsoft Visual C++ Redistributable | 14.x | Microsoft redistributable terms | CRT DLLs |

## Qt LGPLv3

Qt is dynamically linked. See `QT-LGPL-COMPLIANCE.md` for source-offer and
re-linking information. Qt's own notices and bundled third-party licenses
should be read with the Qt distribution; they are not reproduced here.

## Full build warning

`full` includes additional codecs such as libheif/libde265/x265 (GPL/HEVC
patent considerations), libjxl, LibRaw and OpenEXR. The project explicitly does
**not** distribute `full` binaries. Builders are responsible for those
components' licenses and patent obligations.

## Source references

- Qt 6.8.3 sources: https://download.qt.io/official_releases/qt/6.8/6.8.3/submodules/
- Qt licensing: https://www.qt.io/licensing
- Qt LGPL obligations: https://www.qt.io/development/open-source-lgpl-obligations
- libavif: https://github.com/AOMediaCodec/libavif
- dav1d: https://code.videolan.org/videolan/dav1d
- libyuv: https://chromium.googlesource.com/libyuv/libyuv/
- libjpeg-turbo: https://github.com/libjpeg-turbo/libjpeg-turbo
- zlib: https://zlib.net/
