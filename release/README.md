# Release Artifacts

This directory is the curated upload-ready location for binary release assets.

- `standard/` — official `standard` build (Windows x64, unsigned).
- `full-dev/` — non-official `full` developer build (Windows x64, unsigned; GPL/patent responsibilities apply).

Build scripts still emit to `dist/`; maintainers copy selected artifacts here for
a GitHub release or repository upload. For a public GitHub release, prefer
attaching these files to the Release page and keep only `SHA256SUMS*.txt` and
this README in the source tree if binary size becomes a concern.

The project ships `standard` as the official binary. `full` is explicitly not an
official binary distribution.
