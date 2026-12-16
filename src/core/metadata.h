// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QByteArray>
#include <QString>
#include <QStringList>

namespace amickpic {

// M2 alpha metadata scope: preserve raw EXIF (JPEG APP1) and ICC (JPEG APP2
// or QImage color space). EXIF orientation is normalized to 1 after
// auto-transform so the pixels are not rotated twice.
struct ImageMetadata {
    QByteArray exif;
    QByteArray icc;
    QStringList warnings;

    bool hasExif() const;
    bool hasIcc() const;
};

ImageMetadata readMetadata(const QString& path);
QByteArray normalizeExifOrientation(const QByteArray& exif);
bool writeJpegExif(const QString& path, const QByteArray& exif, QString* error);

} // namespace amickpic
