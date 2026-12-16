// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QSize>
#include <QString>
#include <QStringList>

namespace amickpic {

struct ConvertOptions {
    QString outputPath;
    QString format;           // empty = infer from outputPath
    int quality = 90;         // -1 = codec default
    int maxLongEdge = 0;      // 0 = keep original raster size
    bool preserveMetadata = true;
};

struct ConvertResult {
    bool ok = false;
    QSize size;
    QSize inputSize;
    QString error;
    QStringList warnings;
};

ConvertResult convertFile(const QString& inputPath, const ConvertOptions& options);

} // namespace amickpic
