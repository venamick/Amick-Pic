// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "presets.h"

namespace amickpic {

QVector<Preset> builtinPresets() {
    return {
        {QStringLiteral("web"), QStringLiteral("Web (WebP)"), QStringLiteral("webp"), 82, 1920, false},
        {QStringLiteral("mail"), QStringLiteral("Email (JPEG)"), QStringLiteral("jpeg"), 85, 1600, false},
        {QStringLiteral("icon"), QStringLiteral("Icon (PNG 512)"), QStringLiteral("png"), -1, 512, true},
        {QStringLiteral("print"), QStringLiteral("Print (PNG)"), QStringLiteral("png"), -1, 0, true},
    };
}

const Preset* findPreset(const QString& id) {
    static const QVector<Preset> presets = builtinPresets();
    for (const Preset& p : presets) {
        if (p.id == id.toLower()) return &p;
    }
    return nullptr;
}

} // namespace amickpic
