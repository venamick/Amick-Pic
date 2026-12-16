// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QString>
#include <QStringList>

namespace amickpic {

struct SvgScanResult {
    bool scanned = false;
    bool safe = false;
    QString text;
    QStringList reasons;
};

// Reads .svg/.svgz (bounded to 10 MB decompressed) and applies the M1
// application-level rejection rules before the SVG reaches QtSvg.
SvgScanResult scanSvgFile(const QString& path);
QStringList inspectSvgText(const QString& text);

} // namespace amickpic
