# Qt LGPLv3 Compliance Notes

Amick Pic 0.1.0 standard Windows package dynamically links Qt 6.8.3 DLLs
(`Qt6Core.dll`, `Qt6Gui.dll`, `Qt6Svg.dll`, `Qt6Widgets.dll`, `Qt6Network.dll`)
and Qt plugins.

## Obligations checklist

- [x] Qt is dynamically linked; users can replace Qt DLLs with compatible builds.
- [x] Qt DLLs are included in the portable package and installer.
- [x] Package includes `LICENSE` (GPLv3) and `THIRD-PARTY-NOTICES.md`.
- [x] Source location for Qt 6.8.3 recorded:
      https://download.qt.io/official_releases/qt/6.8/6.8.3/submodules/
- [ ] Publish a written Qt source offer alongside any public download page
      (release manager action).
- [ ] Include Qt's own license/third-party notice files from the exact Qt
      distribution in the public release (if required by the chosen Qt package).
- [ ] Confirm any future signing/notarization does not prevent replacing Qt DLLs.

## Re-linking

The application loads Qt DLLs from the application directory. Users may replace
those DLLs with a compatible Qt 6.8 build; the project does not impose an
anti-replacement technical measure. The package is currently unsigned.

## Source offer

For a public binary release, the release page should state that corresponding
source for the GPLv3 project and the LGPLv3 Qt modules is available from the
project repository and the Qt source locations above. A maintainer should
confirm the final wording before publishing.
