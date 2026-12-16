// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QImage>
#include <QString>

namespace amickpic {

// Each function returns a null QImage and sets *error when the codec is not
// compiled in, the file is unsupported, or decoding fails.
QImage decodeHeif(const QString& path, QString* error);
QImage decodeAvif(const QString& path, QString* error);
QImage decodeJxl(const QString& path, QString* error);
QImage decodeRaw(const QString& path, QString* error);
QImage decodeExr(const QString& path, QString* error);

bool encodeHeif(const QImage& image, const QString& path, QString* error);

} // namespace amickpic
