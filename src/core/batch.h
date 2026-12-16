// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#pragma once

#include <QDateTime>
#include <QJsonObject>
#include <QSize>
#include <QString>
#include <QStringList>
#include <QVector>

#include <atomic>
#include <functional>
#include <memory>

namespace amickpic {

enum class ConflictPolicy {
    Skip,
    Overwrite,
    Rename,
};

struct BatchOptions {
    QStringList inputs;
    QString outputDir;
    QString format;
    int quality = 85;
    int maxLongEdge = 0;
    int jobs = 0;
    bool recursive = false;
    bool dryRun = false;
    bool failFast = false;
    bool preserveMetadata = true;
    ConflictPolicy conflict = ConflictPolicy::Rename;
};

struct BatchItemResult {
    QString input;
    QString output;
    QString state; // succeeded | failed | skipped | cancelled | planned
    qint64 inputBytes = 0;
    qint64 outputBytes = 0;
    QSize inputSize;
    QSize outputSize;
    double elapsedMs = 0.0;
    QStringList warnings;
    QString error;
};

struct BatchReport {
    QDateTime startedAt;
    QDateTime finishedAt;
    QString format;
    int quality = 0;
    int total = 0;
    int succeeded = 0;
    int failed = 0;
    int skipped = 0;
    int cancelled = 0;
    int planned = 0;
    QVector<BatchItemResult> items;
};

QStringList collectBatchInputs(const QStringList& paths, bool recursive);
BatchReport runBatch(const BatchOptions& options,
                     const std::function<void(int, int)>& progress = {},
                     const std::shared_ptr<std::atomic_bool>& cancel = {});
QJsonObject batchReportToJson(const BatchReport& report);
QString batchReportToCsv(const BatchReport& report);

} // namespace amickpic
