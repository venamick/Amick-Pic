// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QString>
#include <QVector>

namespace amickpic {

struct Preset {
    QString id;
    QString displayName;
    QString format;
    int quality = 90;
    int maxLongEdge = 0;
    bool lossless = false;
};

QVector<Preset> builtinPresets();
const Preset* findPreset(const QString& id);

} // namespace amickpic
