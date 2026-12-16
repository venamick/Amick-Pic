// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QImage>
#include <QSize>
#include <QString>

namespace amickpic {

struct ImageInfo {
    bool ok = false;
    QString format;
    QSize size;
    bool hasAlpha = false;
    int depth = 0;
    QString error;
};

// Loads raster/SVG. For SVG, targetSize is used as a bounding box and the
// aspect ratio is preserved; raster images ignore targetSize in this M1 path.
QImage loadImage(const QString& path, const QSize& targetSize, QString* error);
ImageInfo probeImage(const QString& path);

// Writes through QSaveFile for atomic output. HEIC uses the optional libheif
// writer when the build/profile enables it.
bool saveImage(const QImage& image, const QString& path, const QString& format,
               int quality, QString* error);

QString canonicalFormat(const QString& formatOrSuffix);
bool isSvgPath(const QString& path);

} // namespace amickpic
