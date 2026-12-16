// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "metadata.h"

#include <QFile>
#include <QMap>
#include <QSaveFile>

namespace amickpic {

namespace {

quint16 read16(const QByteArray& data, int offset, bool little) {
    if (offset < 0 || offset + 2 > data.size()) return 0;
    const auto* p = reinterpret_cast<const uchar*>(data.constData() + offset);
    return little ? quint16(p[0] | (p[1] << 8)) : quint16((p[0] << 8) | p[1]);
}

quint32 read32(const QByteArray& data, int offset, bool little) {
    if (offset < 0 || offset + 4 > data.size()) return 0;
    const auto* p = reinterpret_cast<const uchar*>(data.constData() + offset);
    if (little) {
        return quint32(p[0]) | (quint32(p[1]) << 8) | (quint32(p[2]) << 16) |
               (quint32(p[3]) << 24);
    }
    return (quint32(p[0]) << 24) | (quint32(p[1]) << 16) | (quint32(p[2]) << 8) |
           quint32(p[3]);
}

void write16(QByteArray& data, int offset, quint16 value, bool little) {
    if (offset < 0 || offset + 2 > data.size()) return;
    auto* p = reinterpret_cast<uchar*>(data.data() + offset);
    if (little) {
        p[0] = uchar(value & 0xff);
        p[1] = uchar((value >> 8) & 0xff);
    } else {
        p[0] = uchar((value >> 8) & 0xff);
        p[1] = uchar(value & 0xff);
    }
}

constexpr char kExifHeader[] = "Exif\0\0";
constexpr int kExifHeaderSize = 6;

} // namespace

bool ImageMetadata::hasExif() const {
    return exif.size() > kExifHeaderSize &&
           exif.startsWith(QByteArray(kExifHeader, kExifHeaderSize));
}

bool ImageMetadata::hasIcc() const {
    return !icc.isEmpty();
}

ImageMetadata readMetadata(const QString& path) {
    ImageMetadata result;
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly)) return result;
    const QByteArray data = file.readAll();
    if (data.size() < 4 || uchar(data.at(0)) != 0xFF || uchar(data.at(1)) != 0xD8) {
        return result; // M2 alpha: JPEG EXIF/ICC raw parser only
    }

    QMap<int, QByteArray> iccChunks;
    int pos = 2;
    while (pos + 4 <= data.size()) {
        if (uchar(data.at(pos)) != 0xFF) {
            ++pos;
            continue;
        }
        while (pos < data.size() && uchar(data.at(pos)) == 0xFF) ++pos;
        if (pos >= data.size()) break;
        const int marker = uchar(data.at(pos++));
        if (marker == 0xD8 || marker == 0x01 || (marker >= 0xD0 && marker <= 0xD7)) continue;
        if (marker == 0xD9 || marker == 0xDA) break;
        if (pos + 2 > data.size()) break;
        const int length = (uchar(data.at(pos)) << 8) | uchar(data.at(pos + 1));
        if (length < 2 || pos + length > data.size()) break;
        const int begin = pos + 2;
        const int size = length - 2;
        const QByteArray segment = data.mid(begin, size);

        if (marker == 0xE1 && segment.startsWith(QByteArray(kExifHeader, kExifHeaderSize))) {
            result.exif = segment;
        } else if (marker == 0xE2 && segment.startsWith(QByteArrayLiteral("ICC_PROFILE\0"))) {
            if (segment.size() >= 14) {
                const int sequence = uchar(segment.at(12));
                const int channels = uchar(segment.at(13));
                if (sequence >= 1 && channels >= 1) {
                    iccChunks.insert(sequence, segment.mid(14));
                }
            }
        }
        pos += length;
    }

    if (!iccChunks.isEmpty()) {
        QByteArray combined;
        for (auto it = iccChunks.constBegin(); it != iccChunks.constEnd(); ++it) combined += it.value();
        result.icc = combined;
    }
    return result;
}

QByteArray normalizeExifOrientation(const QByteArray& exif) {
    if (!exif.startsWith(QByteArray(kExifHeader, kExifHeaderSize))) return exif;
    QByteArray out = exif;
    const int tiff = kExifHeaderSize;
    if (out.size() < tiff + 8) return out;
    if (out.at(tiff) == 'I' && out.at(tiff + 1) == 'I') {
        // little endian
    } else if (out.at(tiff) == 'M' && out.at(tiff + 1) == 'M') {
        // big endian
    } else {
        return out;
    }
    const bool little = out.at(tiff) == 'I';
    if (read16(out, tiff + 2, little) != 0x002A) return out;
    const quint32 ifdOffset = read32(out, tiff + 4, little);
    const qint64 ifd = qint64(tiff) + qint64(ifdOffset);
    if (ifd < 0 || ifd + 2 > out.size()) return out;
    const int count = read16(out, int(ifd), little);
    for (int i = 0; i < count; ++i) {
        const qint64 entry = ifd + 2 + qint64(i) * 12;
        if (entry + 12 > out.size()) break;
        const quint16 tag = read16(out, int(entry), little);
        if (tag != 0x0112) continue;
        const quint16 type = read16(out, int(entry) + 2, little);
        const quint32 valueCount = read32(out, int(entry) + 4, little);
        if (type != 3 || valueCount == 0) return out;
        const int valueOffset = int(entry) + 8;
        // EXIF Orientation is SHORT count=1; value 1 means top-left.
        if (little) {
            out[valueOffset] = 1;
            out[valueOffset + 1] = 0;
            out[valueOffset + 2] = 0;
            out[valueOffset + 3] = 0;
        } else {
            out[valueOffset] = 0;
            out[valueOffset + 1] = 1;
            out[valueOffset + 2] = 0;
            out[valueOffset + 3] = 0;
        }
        return out;
    }
    return out;
}

bool writeJpegExif(const QString& path, const QByteArray& exif, QString* error) {
    if (exif.isEmpty()) return true;
    if (!exif.startsWith(QByteArray(kExifHeader, kExifHeaderSize))) {
        if (error) *error = QStringLiteral("invalid EXIF payload");
        return false;
    }
    if (exif.size() + 2 > 65535) {
        if (error) *error = QStringLiteral("EXIF payload too large for JPEG APP1");
        return false;
    }
    QFile in(path);
    if (!in.open(QIODevice::ReadOnly)) {
        if (error) *error = in.errorString();
        return false;
    }
    const QByteArray data = in.readAll();
    in.close();
    if (data.size() < 2 || uchar(data.at(0)) != 0xFF || uchar(data.at(1)) != 0xD8) {
        if (error) *error = QStringLiteral("output is not a JPEG");
        return false;
    }

    QByteArray out;
    out.reserve(data.size() + exif.size() + 4);
    out.append(char(0xFF));
    out.append(char(0xD8));
    out.append(char(0xFF));
    out.append(char(0xE1));
    const int length = exif.size() + 2;
    out.append(char((length >> 8) & 0xFF));
    out.append(char(length & 0xFF));
    out.append(exif);
    out.append(data.constData() + 2, data.size() - 2);

    QSaveFile file(path);
    if (!file.open(QIODevice::WriteOnly)) {
        if (error) *error = file.errorString();
        return false;
    }
    if (file.write(out) != out.size() || !file.commit()) {
        if (error) *error = file.errorString();
        return false;
    }
    return true;
}

} // namespace amickpic
