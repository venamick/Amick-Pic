# Amick Pic Full Developer Build Notice

This package is a **full developer build**, not the official Amick Pic binary
release.

The official binaries are the `standard` profile and are maintained separately
in `AmickPic-0.1.0-win64-portable.zip` / `AmickPic-0.1.0-win64-setup.exe`.
`full` is explicitly **not distributed as an official binary**.

## What this package contains

- HEIC/HEIF read (libheif/libde265) and HEIC encode (libheif/x265)
- AVIF read (libavif/dav1d)
- JPEG XL read (libjxl)
- Camera RAW read (LibRaw)
- OpenEXR read
- All standard formats and SVG/SVGZ support

## License / patent warning

- x265 is GPL-2.0-or-later (and available under a commercial license). This
  full package is a GPL-compatible build.
- HEIC/HEVC, AVIF and other codecs may require patent licenses from the
  relevant patent pools for distribution or use.
- Builders/distributors are responsible for confirming GPL, patent and other
  obligations before distributing this package.
- The project's CLA and historical-version commitments continue to apply; this
  developer package does not change them.

## Status

- Unsigned; no notarization.
- Windows x64.
- No guarantee of official support, release cadence or binary distribution.
- Use `standard` for the official release.
