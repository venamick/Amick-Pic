// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "image_io.h"

#include "svg_sanitizer.h"
#include "codecs/optional_codecs.h"

#include <QFile>
#include <QFileInfo>
#include <QImageReader>
#include <QImageWriter>
#include <QPainter>
#include <QSvgRenderer>
#include <QSaveFile>
#include <QSize>

#include <algorithm>

#ifndef AMICKPIC_WITH_HEIF
#  define AMICKPIC_WITH_HEIF 0
#endif
#ifndef AMICKPIC_WITH_AVIF
#  define AMICKPIC_WITH_AVIF 0
#endif
#ifndef AMICKPIC_WITH_JXL
#  define AMICKPIC_WITH_JXL 0
#endif
#ifndef AMICKPIC_WITH_RAW
#  define AMICKPIC_WITH_RAW 0
#endif
#ifndef AMICKPIC_WITH_EXR
#  define AMICKPIC_WITH_EXR 0
#endif
#ifndef AMICKPIC_ENABLE_HEIC_ENCODE
#  define AMICKPIC_ENABLE_HEIC_ENCODE 0
#endif

namespace amickpic {

namespace {

constexpr qint64 kMaxJpegTailScan = 64 * 1024;
constexpr qint64 kMaxPixels = 100000000LL;

bool jpegHasEoi(const QString& path) {
    QFile f(path);
    if (!f.open(QIODevice::ReadOnly) || f.size() < 2) return false;
    const qint64 scan = std::min<qint64>(f.size(), kMaxJpegTailScan);
    if (!f.seek(f.size() - scan)) return false;
    const QByteArray tail = f.read(scan);
    return tail.lastIndexOf(QByteArray("\xFF\xD9", 2)) >= 0;
}

bool isRawSuffix(const QString& suffix) {
    static const QStringList raw = {
        QStringLiteral("nef"), QStringLiteral("dng"), QStringLiteral("cr2"), QStringLiteral("cr3"),
        QStringLiteral("arw"), QStringLiteral("raf"), QStringLiteral("rw2"), QStringLiteral("orf"),
        QStringLiteral("pef"), QStringLiteral("srw"), QStringLiteral("nrw"), QStringLiteral("raw"),
    };
    return raw.contains(suffix);
}

QImage loadSvg(const QString& path, const QSize& requested, QString* error) {
    const SvgScanResult scan = scanSvgFile(path);
    if (!scan.safe) {
        if (error) {
            *error = QStringLiteral("SVG rejected: ") + scan.reasons.join(QStringLiteral(", "));
        }
        return {};
    }

    QSvgRenderer renderer(path);
    if (!renderer.isValid()) {
        if (error) *error = QStringLiteral("SVG parse failed");
        return {};
    }

    QSize source = renderer.defaultSize();
    if (!source.isValid() || source.width() <= 0 || source.height() <= 0) {
        source = QSize(1024, 1024);
    }
    QSize bound = requested;
    if (!bound.isValid() || bound.width() <= 0 || bound.height() <= 0) {
        bound = QSize(1024, 1024);
    }
    bound = bound.boundedTo(QSize(8192, 8192));
    QSize target = source.scaled(bound, Qt::KeepAspectRatio);
    target = target.expandedTo(QSize(1, 1));

    QImage image(target, QImage::Format_ARGB32_Premultiplied);
    if (image.isNull()) {
        if (error) *error = QStringLiteral("cannot allocate SVG target image");
        return {};
    }
    image.fill(Qt::transparent);
    QPainter painter(&image);
    painter.setRenderHint(QPainter::Antialiasing, true);
    renderer.render(&painter, QRectF(QPointF(0, 0), QSizeF(target)));
    painter.end();
    return image;
}

QImage loadRaster(const QString& path, QString* format, QString* error) {
    auto attempt = [&](bool contentDetection) {
        QImageReader reader(path);
        reader.setAutoTransform(true);
        reader.setAllocationLimit(512);
        if (contentDetection) reader.setDecideFormatFromContent(true);
        if (format) *format = QString::fromLatin1(reader.format());
        const QSize declared = reader.size();
        if (declared.width() > 0 && declared.height() > 0 &&
            qint64(declared.width()) * qint64(declared.height()) > kMaxPixels) {
            if (error) *error = QStringLiteral("pixel budget exceeded (100 MP)");
            return QImage();
        }
        QImage image = reader.read();
        if (image.isNull() && error) *error = reader.errorString();
        return image;
    };

    QString firstError;
    QImage image = attempt(false);
    if (error) firstError = *error;
    if (!image.isNull()) return image;
    QString secondError;
    image = attempt(true);
    if (error) secondError = *error;
    if (image.isNull()) {
        if (error) {
            if (!secondError.isEmpty()) {
                *error = secondError;
            } else if (!firstError.isEmpty()) {
                *error = firstError;
            } else {
                *error = QStringLiteral("cannot decode image");
            }
        }
        return {};
    }
    return image;
}

} // namespace

QString canonicalFormat(const QString& formatOrSuffix) {
    const QString s = formatOrSuffix.toLower();
    if (s == QStringLiteral("jpg") || s == QStringLiteral("jpe") || s == QStringLiteral("jfif") ||
        s == QStringLiteral("jpeg")) {
        return QStringLiteral("jpeg");
    }
    if (s == QStringLiteral("tif") || s == QStringLiteral("tiff")) return QStringLiteral("tiff");
    if (s == QStringLiteral("heic") || s == QStringLiteral("heif")) return QStringLiteral("heic");
    if (s == QStringLiteral("cur")) return QStringLiteral("ico");
    if (s == QStringLiteral("pbm") || s == QStringLiteral("pgm") || s == QStringLiteral("ppm")) {
        return QStringLiteral("pnm");
    }
    return s;
}

bool isSvgPath(const QString& path) {
    const QString suffix = QFileInfo(path).suffix().toLower();
    return suffix == QStringLiteral("svg") || suffix == QStringLiteral("svgz");
}

ImageInfo probeImage(const QString& path) {
    ImageInfo info;
    QString error;
    const QImage image = loadImage(path, QSize(), &error);
    if (image.isNull()) {
        info.error = error;
        return info;
    }
    info.ok = true;
    info.size = image.size();
    info.hasAlpha = image.hasAlphaChannel();
    info.depth = image.depth();
    const QString suffix = QFileInfo(path).suffix().toLower();
    if (isSvgPath(path)) {
        info.format = QStringLiteral("svg");
    } else if (suffix == QStringLiteral("heic") || suffix == QStringLiteral("heif")) {
        info.format = QStringLiteral("heic");
    } else if (suffix == QStringLiteral("avif")) {
        info.format = QStringLiteral("avif");
    } else if (suffix == QStringLiteral("jxl")) {
        info.format = QStringLiteral("jxl");
    } else if (suffix == QStringLiteral("exr")) {
        info.format = QStringLiteral("exr");
    } else if (isRawSuffix(suffix)) {
        info.format = QStringLiteral("raw");
    } else {
        QImageReader reader(path);
        info.format = QString::fromLatin1(reader.format());
    }
    return info;
}

QImage loadImage(const QString& path, const QSize& targetSize, QString* error) {
    const QString suffix = QFileInfo(path).suffix().toLower();
    if (isSvgPath(path)) return loadSvg(path, targetSize, error);

#if AMICKPIC_WITH_HEIF
    if (suffix == QStringLiteral("heic") || suffix == QStringLiteral("heif")) {
        return decodeHeif(path, error);
    }
#endif
#if AMICKPIC_WITH_AVIF
    if (suffix == QStringLiteral("avif")) return decodeAvif(path, error);
#endif
#if AMICKPIC_WITH_JXL
    if (suffix == QStringLiteral("jxl")) return decodeJxl(path, error);
#endif
#if AMICKPIC_WITH_RAW
    if (isRawSuffix(suffix)) return decodeRaw(path, error);
#endif
#if AMICKPIC_WITH_EXR
    if (suffix == QStringLiteral("exr")) return decodeExr(path, error);
#endif

    QString format;
    QImage image = loadRaster(path, &format, error);
    if (image.isNull()) return {};

    // Qt's JPEG handler can return a partially decoded image for a truncated
    // file. Reject that path for strict output safety.
    if (format.compare(QStringLiteral("jpeg"), Qt::CaseInsensitive) == 0 && !jpegHasEoi(path)) {
        if (error) *error = QStringLiteral("strict JPEG check failed: missing EOI marker");
        return {};
    }
    return image;
}

bool saveImage(const QImage& image, const QString& path, const QString& format, int quality,
               QString* error) {
    if (image.isNull()) {
        if (error) *error = QStringLiteral("empty image");
        return false;
    }
    const QString fmt = canonicalFormat(format.isEmpty() ? QFileInfo(path).suffix() : format);

#if AMICKPIC_ENABLE_HEIC_ENCODE && AMICKPIC_WITH_HEIF
    if (fmt == QStringLiteral("heic")) {
        return encodeHeif(image, path, error);
    }
#endif

    QSaveFile file(path);
    if (!file.open(QIODevice::WriteOnly)) {
        if (error) *error = file.errorString();
        return false;
    }
    QImageWriter writer(&file, (fmt == QStringLiteral("pnm") ? QStringLiteral("ppm") : fmt).toLatin1());
    if (quality >= 0) writer.setQuality(quality);
    writer.setOptimizedWrite(true);
    if (!writer.write(image)) {
        if (error) *error = writer.errorString();
        return false;
    }
    if (!file.commit()) {
        if (error) *error = file.errorString();
        return false;
    }
    return true;
}

} // namespace amickpic
