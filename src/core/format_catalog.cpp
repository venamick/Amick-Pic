// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "format_catalog.h"

#include <QFileInfo>
#include <QVector>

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

FormatInfo makeRaster(const QString& id, const QString& name, const QStringList& ext,
                      bool read, bool write, const QString& risk = QStringLiteral("None"),
                      const QString& flag = QString(), const QString& state = QString(),
                      const QString& notes = QString()) {
    FormatInfo f;
    f.id = id;
    f.displayName = name;
    f.extensions = ext;
    f.kind = FormatKind::Raster;
    f.canRead = read;
    f.canWrite = write;
    f.patentRisk = risk;
    f.buildFlag = flag;
    f.defaultState = state;
    f.notes = notes;
    return f;
}

} // namespace

QVector<FormatInfo> formatCatalog() {
    QVector<FormatInfo> out;

    out << makeRaster(QStringLiteral("jpeg"), QStringLiteral("JPEG"),
                      {QStringLiteral("jpg"), QStringLiteral("jpeg"), QStringLiteral("jpe"),
                       QStringLiteral("jfif")}, true, true);
    out << makeRaster(QStringLiteral("png"), QStringLiteral("PNG"),
                      {QStringLiteral("png")}, true, true);
    out << makeRaster(QStringLiteral("bmp"), QStringLiteral("BMP"),
                      {QStringLiteral("bmp"), QStringLiteral("dib")}, true, true);
    out << makeRaster(QStringLiteral("gif"), QStringLiteral("GIF"),
                      {QStringLiteral("gif")}, true, false, QStringLiteral("None"),
                      QStringLiteral("AMICKPIC_ENABLE_GIF_WRITE"), QStringLiteral("v1.x"));
    out << makeRaster(QStringLiteral("webp"), QStringLiteral("WebP"),
                      {QStringLiteral("webp")}, true, true, QStringLiteral("Low"));
    out << makeRaster(QStringLiteral("tiff"), QStringLiteral("TIFF"),
                      {QStringLiteral("tif"), QStringLiteral("tiff")}, true, true);
    out << makeRaster(QStringLiteral("ico"), QStringLiteral("ICO"),
                      {QStringLiteral("ico"), QStringLiteral("cur")}, true, true);
    out << makeRaster(QStringLiteral("tga"), QStringLiteral("TGA"),
                      {QStringLiteral("tga"), QStringLiteral("icb"), QStringLiteral("vda"),
                       QStringLiteral("vst")}, true, false);
    out << makeRaster(QStringLiteral("icns"), QStringLiteral("ICNS"),
                      {QStringLiteral("icns")}, true, true);
    out << makeRaster(QStringLiteral("wbmp"), QStringLiteral("WBMP"),
                      {QStringLiteral("wbmp")}, true, true);
    out << makeRaster(QStringLiteral("pnm"), QStringLiteral("Netpbm"),
                      {QStringLiteral("pbm"), QStringLiteral("pgm"), QStringLiteral("ppm")},
                      true, true);
    out << makeRaster(QStringLiteral("xbm"), QStringLiteral("XBM"),
                      {QStringLiteral("xbm")}, true, true);
    out << makeRaster(QStringLiteral("xpm"), QStringLiteral("XPM"),
                      {QStringLiteral("xpm")}, true, true);
    out << makeRaster(QStringLiteral("heif"), QStringLiteral("HEIC/HEIF"),
                      {QStringLiteral("heic"), QStringLiteral("heif")},
                      AMICKPIC_WITH_HEIF != 0,
                      AMICKPIC_ENABLE_HEIC_ENCODE != 0,
                      QStringLiteral("High"), QStringLiteral("AMICKPIC_ENABLE_HEIF_READ"),
                      QStringLiteral("full/custom"), QStringLiteral("HEVC 专利；libheif"));
    out << makeRaster(QStringLiteral("avif"), QStringLiteral("AVIF"),
                      {QStringLiteral("avif")}, AMICKPIC_WITH_AVIF != 0, false,
                      QStringLiteral("Low"), QStringLiteral("AMICKPIC_ENABLE_AVIF"),
                      QStringLiteral("standard"), QStringLiteral("libavif/dav1d"));
    out << makeRaster(QStringLiteral("jxl"), QStringLiteral("JPEG XL"),
                      {QStringLiteral("jxl")}, AMICKPIC_WITH_JXL != 0, false,
                      QStringLiteral("Low"), QStringLiteral("AMICKPIC_ENABLE_JXL"),
                      QStringLiteral("full/custom"), QStringLiteral("libjxl"));
    out << makeRaster(QStringLiteral("raw"), QStringLiteral("Camera RAW"),
                      {QStringLiteral("nef"), QStringLiteral("dng"), QStringLiteral("cr2"),
                       QStringLiteral("cr3"), QStringLiteral("arw"), QStringLiteral("raf"),
                       QStringLiteral("rw2"), QStringLiteral("orf"), QStringLiteral("pef"),
                       QStringLiteral("srw"), QStringLiteral("nrw"), QStringLiteral("raw")},
                      AMICKPIC_WITH_RAW != 0, false, QStringLiteral("Medium"),
                      QStringLiteral("AMICKPIC_ENABLE_RAW"), QStringLiteral("full/custom"),
                      QStringLiteral("LibRaw"));
    out << makeRaster(QStringLiteral("exr"), QStringLiteral("OpenEXR"),
                      {QStringLiteral("exr")}, AMICKPIC_WITH_EXR != 0, false,
                      QStringLiteral("None"), QStringLiteral("AMICKPIC_ENABLE_EXR"),
                      QStringLiteral("full/custom"), QStringLiteral("OpenEXR"));

    FormatInfo svg;
    svg.id = QStringLiteral("svg");
    svg.displayName = QStringLiteral("SVG/SVGZ");
    svg.extensions = {QStringLiteral("svg"), QStringLiteral("svgz")};
    svg.kind = FormatKind::Vector;
    svg.canRead = true;
    svg.canWrite = false;
    svg.patentRisk = QStringLiteral("None");
    svg.buildFlag = QStringLiteral("Qt6::Svg");
    svg.defaultState = QStringLiteral("standard");
    svg.notes = QStringLiteral("QtSvg + application sanitizer; rasterize only");
    out << svg;

    return out;
}

const FormatInfo* findFormatByExtension(const QString& pathOrExtension) {
    QString ext = QFileInfo(pathOrExtension).suffix().toLower();
    if (ext.isEmpty()) ext = pathOrExtension.toLower();
    static const QVector<FormatInfo> catalog = formatCatalog();
    for (const FormatInfo& f : catalog) {
        if (f.extensions.contains(ext)) return &f;
    }
    return nullptr;
}

const FormatInfo* findFormatById(const QString& id) {
    static const QVector<FormatInfo> catalog = formatCatalog();
    const QString want = id.toLower();
    for (const FormatInfo& f : catalog) {
        if (f.id == want) return &f;
    }
    return nullptr;
}

QStringList supportedReadExtensions() {
    QStringList out;
    for (const FormatInfo& f : formatCatalog()) {
        if (f.canRead) out << f.extensions;
    }
    out.removeDuplicates();
    return out;
}

QStringList supportedWriteExtensions() {
    QStringList out;
    for (const FormatInfo& f : formatCatalog()) {
        if (f.canWrite) out << f.extensions;
    }
    out.removeDuplicates();
    return out;
}

QStringList filterNames(const QVector<FormatInfo>& formats, bool read) {
    QStringList out;
    for (const FormatInfo& f : formats) {
        if (read ? f.canRead : f.canWrite) out << f.extensions;
    }
    out.removeDuplicates();
    return out;
}

} // namespace amickpic
