// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "svg_sanitizer.h"

#include <QFile>
#include <QFileInfo>
#include <QRegularExpression>

#include <zlib.h>

namespace amickpic {

namespace {

constexpr qint64 kMaxSvgBytes = 10 * 1024 * 1024;

QString readUncompressed(const QString& path, bool* ok, QString* error) {
    QFile f(path);
    if (!f.open(QIODevice::ReadOnly)) {
        if (error) *error = QStringLiteral("cannot open SVG");
        if (ok) *ok = false;
        return {};
    }
    const QByteArray data = f.read(kMaxSvgBytes + 1);
    if (data.size() > kMaxSvgBytes) {
        if (error) *error = QStringLiteral("SVG exceeds 10 MB inspection limit");
        if (ok) *ok = false;
        return {};
    }
    if (ok) *ok = true;
    return QString::fromUtf8(data);
}

QString readGzip(const QString& path, bool* ok, QString* error) {
    gzFile gz = gzopen(path.toUtf8().constData(), "rb");
    if (!gz) {
        if (error) *error = QStringLiteral("cannot open SVGZ");
        if (ok) *ok = false;
        return {};
    }
    QByteArray out;
    char buffer[64 * 1024];
    for (;;) {
        const int n = gzread(gz, buffer, sizeof(buffer));
        if (n < 0) {
            if (error) *error = QStringLiteral("SVGZ decompression failed");
            gzclose(gz);
            if (ok) *ok = false;
            return {};
        }
        if (n == 0) break;
        out.append(buffer, n);
        if (out.size() > kMaxSvgBytes) {
            if (error) *error = QStringLiteral("SVGZ decompressed size exceeds 10 MB inspection limit");
            gzclose(gz);
            if (ok) *ok = false;
            return {};
        }
    }
    gzclose(gz);
    if (ok) *ok = true;
    return QString::fromUtf8(out);
}

} // namespace

QStringList inspectSvgText(const QString& text) {
    QStringList reasons;
    const QString lower = text.toLower();
    if (lower.contains(QStringLiteral("<!doctype")) || lower.contains(QStringLiteral("<!entity")))
        reasons << QStringLiteral("DTD/ENTITY");
    if (lower.contains(QStringLiteral("<script"))) reasons << QStringLiteral("script");

    static const QRegularExpression eventHandler(QStringLiteral(R"(\bon[a-z]+\s*=)"),
                                                 QRegularExpression::CaseInsensitiveOption);
    if (eventHandler.match(text).hasMatch()) reasons << QStringLiteral("event handler");
    static const QRegularExpression externalHref(
        QStringLiteral(R"(href\s*=\s*["']\s*(?:https?:|file:))"),
        QRegularExpression::CaseInsensitiveOption);
    if (externalHref.match(text).hasMatch()) reasons << QStringLiteral("external href");
    static const QRegularExpression externalUrl(
        QStringLiteral(R"(url\s*\(\s*["']?\s*(?:https?:|file:))"),
        QRegularExpression::CaseInsensitiveOption);
    if (externalUrl.match(text).hasMatch()) reasons << QStringLiteral("external url()");
    if (lower.contains(QStringLiteral("javascript:"))) reasons << QStringLiteral("javascript:");
    if (lower.contains(QStringLiteral("@import"))) reasons << QStringLiteral("CSS @import");
    return reasons;
}

SvgScanResult scanSvgFile(const QString& path) {
    SvgScanResult result;
    bool ok = false;
    QString error;
    const bool gzip = QFileInfo(path).suffix().compare(QStringLiteral("svgz"), Qt::CaseInsensitive) == 0;
    result.text = gzip ? readGzip(path, &ok, &error) : readUncompressed(path, &ok, &error);
    result.scanned = true;
    if (!ok) {
        result.reasons << error;
        result.safe = false;
        return result;
    }
    result.reasons = inspectSvgText(result.text);
    result.safe = result.reasons.isEmpty();
    return result;
}

} // namespace amickpic
