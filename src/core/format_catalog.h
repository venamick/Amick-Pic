// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QString>
#include <QStringList>
#include <QVector>

namespace amickpic {

enum class FormatKind {
    Raster,
    Vector,
};

struct FormatInfo {
    QString id;
    QString displayName;
    QStringList extensions;
    FormatKind kind = FormatKind::Raster;
    bool canRead = false;
    bool canWrite = false;
    QString patentRisk;
    QString buildFlag;
    QString defaultState;
    QString notes;
};

// The catalog is the runtime capability view. It follows the product build
// options (standard/full/custom), not only the Qt plugin list.
QVector<FormatInfo> formatCatalog();
const FormatInfo* findFormatByExtension(const QString& pathOrExtension);
const FormatInfo* findFormatById(const QString& id);
QStringList supportedReadExtensions();
QStringList supportedWriteExtensions();
QStringList filterNames(const QVector<FormatInfo>& formats, bool read);

} // namespace amickpic
