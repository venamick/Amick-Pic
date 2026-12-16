// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "conversion.h"

#include "image_io.h"
#include "metadata.h"

#include <QColorSpace>
#include <QFileInfo>
#include <QImage>

namespace amickpic {

ConvertResult convertFile(const QString& inputPath, const ConvertOptions& options) {
    ConvertResult result;
    if (options.outputPath.trimmed().isEmpty()) {
        result.error = QStringLiteral("empty output path");
        return result;
    }

    ImageMetadata metadata;
    if (options.preserveMetadata) metadata = readMetadata(inputPath);

    QSize target;
    if (options.maxLongEdge > 0) target = QSize(options.maxLongEdge, options.maxLongEdge);
    QString error;
    QImage image = loadImage(inputPath, target, &error);
    if (image.isNull()) {
        result.error = error;
        return result;
    }
    result.inputSize = image.size();
    if (!metadata.icc.isEmpty() && !image.colorSpace().isValid()) {
        const QColorSpace space = QColorSpace::fromIccProfile(metadata.icc);
        if (space.isValid()) image.setColorSpace(space);
    }

    if (options.maxLongEdge > 0 &&
        (image.width() > options.maxLongEdge || image.height() > options.maxLongEdge)) {
        image = image.scaled(QSize(options.maxLongEdge, options.maxLongEdge), Qt::KeepAspectRatio,
                             Qt::SmoothTransformation);
    }

    const QString format = options.format.isEmpty()
                               ? QFileInfo(options.outputPath).suffix()
                               : options.format;
    if (!saveImage(image, options.outputPath, format, options.quality, &error)) {
        result.error = error;
        return result;
    }

    if (options.preserveMetadata && metadata.hasExif()) {
        if (canonicalFormat(format) == QStringLiteral("jpeg")) {
            if (!writeJpegExif(options.outputPath, normalizeExifOrientation(metadata.exif),
                                &error)) {
                result.warnings << QStringLiteral("EXIF write failed: ") + error;
            }
        } else {
            result.warnings << QStringLiteral("EXIF is not preserved for this output format");
        }
    }

    result.ok = true;
    result.size = image.size();
    return result;
}

} // namespace amickpic
