// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "batch.h"

#include "conversion.h"
#include "format_catalog.h"
#include "image_io.h"

#include <QDir>
#include <QDirIterator>
#include <QElapsedTimer>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonDocument>
#include <QSet>

#include <algorithm>
#include <mutex>
#include <thread>

namespace amickpic {

namespace {

QString resolveOutput(const QString& input, const BatchOptions& options,
                      const QString& outputDir, QSet<QString>& reserved, bool* skipped) {
    const QFileInfo in(input);
    const QString ext = (options.format.isEmpty() ? in.suffix() : options.format).toLower();
    const QString base = in.completeBaseName().isEmpty() ? QStringLiteral("image") : in.completeBaseName();
    QString candidate = QDir(outputDir).filePath(base + QLatin1Char('.') + ext);
    *skipped = false;

    auto taken = [&](const QString& path) {
        return QFileInfo::exists(path) || reserved.contains(path);
    };
    if (!taken(candidate)) {
        reserved.insert(candidate);
        return candidate;
    }
    if (options.conflict == ConflictPolicy::Overwrite && !reserved.contains(candidate)) {
        reserved.insert(candidate);
        return candidate;
    }
    if (options.conflict == ConflictPolicy::Skip) {
        *skipped = true;
        reserved.insert(candidate);
        return candidate;
    }
    int index = 1;
    while (taken(candidate)) {
        candidate = QDir(outputDir).filePath(
            base + QStringLiteral("-%1.").arg(index++) + ext);
    }
    reserved.insert(candidate);
    return candidate;
}

QString csvEscape(QString value) {
    value.replace(QLatin1Char('"'), QStringLiteral("\"\""));
    if (value.contains(QLatin1Char(',')) || value.contains(QLatin1Char('"')) ||
        value.contains(QLatin1Char('\n'))) {
        return QStringLiteral("\"") + value + QStringLiteral("\"");
    }
    return value;
}

} // namespace

QStringList collectBatchInputs(const QStringList& paths, bool recursive) {
    QStringList out;
    QSet<QString> seen;
    for (const QString& path : paths) {
        const QFileInfo info(path);
        if (info.isDir()) {
            QDirIterator it(path, QDir::Files,
                            recursive ? QDirIterator::Subdirectories : QDirIterator::NoIteratorFlags);
            while (it.hasNext()) {
                const QString file = it.next();
                const FormatInfo* format = findFormatByExtension(file);
                if (!format || !format->canRead) continue;
                const QString key = QFileInfo(file).absoluteFilePath();
                if (!seen.contains(key)) {
                    seen.insert(key);
                    out << key;
                }
            }
        } else {
            const QString key = info.absoluteFilePath();
            if (!seen.contains(key)) {
                seen.insert(key);
                out << path;
            }
        }
    }
    out.sort(Qt::CaseInsensitive);
    return out;
}

BatchReport runBatch(const BatchOptions& options,
                     const std::function<void(int, int)>& progress,
                     const std::shared_ptr<std::atomic_bool>& cancel) {
    BatchReport report;
    report.startedAt = QDateTime::currentDateTime();
    report.format = options.format;
    report.quality = options.quality;

    const QStringList inputs = collectBatchInputs(options.inputs, options.recursive);
    report.total = int(inputs.size());
    report.items.resize(report.total);
    if (inputs.isEmpty()) {
        report.finishedAt = QDateTime::currentDateTime();
        return report;
    }

    QString outputDir = options.outputDir.trimmed();
    if (outputDir.isEmpty()) outputDir = QDir::currentPath();
    if (!options.dryRun) QDir().mkpath(outputDir);

    std::atomic<int> next{0};
    std::atomic<int> completed{0};
    std::atomic<bool> stop{false};
    QSet<QString> reserved;
    std::mutex outputMutex;
    std::mutex progressMutex;
    int threadCount = options.jobs > 0 ? options.jobs : 4;
    threadCount = std::max(1, std::min<int>(threadCount, report.total));

    auto worker = [&] {
        for (;;) {
            if (stop.load() || (cancel && cancel->load())) {
                stop.store(true);
                break;
            }
            const int index = next.fetch_add(1);
            if (index >= report.total) break;

            BatchItemResult& item = report.items[index];
            item.input = inputs.at(index);
            item.inputBytes = QFileInfo(item.input).size();
            QElapsedTimer timer;
            timer.start();

            if (cancel && cancel->load()) {
                item.state = QStringLiteral("cancelled");
                const int done = completed.fetch_add(1) + 1;
                if (progress) {
                    std::lock_guard<std::mutex> lock(progressMutex);
                    progress(done, report.total);
                }
                continue;
            }

            bool skipped = false;
            {
                std::lock_guard<std::mutex> lock(outputMutex);
                item.output = resolveOutput(item.input, options, outputDir, reserved, &skipped);
            }
            if (skipped) {
                item.state = QStringLiteral("skipped");
                item.outputBytes = QFileInfo::exists(item.output) ? QFileInfo(item.output).size() : 0;
                item.elapsedMs = double(timer.nsecsElapsed()) / 1.0e6;
                const int done = completed.fetch_add(1) + 1;
                if (progress) {
                    std::lock_guard<std::mutex> lock(progressMutex);
                    progress(done, report.total);
                }
                continue;
            }

            if (options.dryRun) {
                const ImageInfo info = probeImage(item.input);
                item.inputSize = info.size;
                item.state = QStringLiteral("planned");
                item.error = info.ok ? QString() : info.error;
                if (!info.ok) item.state = QStringLiteral("failed");
                item.elapsedMs = double(timer.nsecsElapsed()) / 1.0e6;
                const int done = completed.fetch_add(1) + 1;
                if (progress) {
                    std::lock_guard<std::mutex> lock(progressMutex);
                    progress(done, report.total);
                }
                continue;
            }

            if (QFileInfo(item.output).absoluteFilePath() == QFileInfo(item.input).absoluteFilePath()) {
                item.state = QStringLiteral("failed");
                item.error = QStringLiteral("refusing to overwrite input file");
            } else {
                ConvertOptions convert;
                convert.outputPath = item.output;
                convert.format = options.format;
                convert.quality = options.quality;
                convert.maxLongEdge = options.maxLongEdge;
                convert.preserveMetadata = options.preserveMetadata;
                const ConvertResult result = convertFile(item.input, convert);
                item.state = result.ok ? QStringLiteral("succeeded") : QStringLiteral("failed");
                item.error = result.error;
                item.inputSize = result.inputSize;
                item.outputSize = result.size;
                item.outputBytes = result.ok && QFileInfo::exists(item.output)
                                       ? QFileInfo(item.output).size()
                                       : 0;
                item.warnings = result.warnings;
                if (!result.ok && options.failFast) stop.store(true);
            }
            item.elapsedMs = double(timer.nsecsElapsed()) / 1.0e6;
            const int done = completed.fetch_add(1) + 1;
            if (progress) {
                std::lock_guard<std::mutex> lock(progressMutex);
                progress(done, report.total);
            }
        }
    };

    std::vector<std::thread> threads;
    threads.reserve(size_t(threadCount));
    for (int i = 0; i < threadCount; ++i) threads.emplace_back(worker);
    for (std::thread& t : threads) t.join();

    for (BatchItemResult& item : report.items) {
        if (item.state.isEmpty()) item.state = QStringLiteral("cancelled");
        if (item.state == QStringLiteral("succeeded")) ++report.succeeded;
        else if (item.state == QStringLiteral("failed")) ++report.failed;
        else if (item.state == QStringLiteral("skipped")) ++report.skipped;
        else if (item.state == QStringLiteral("planned")) ++report.planned;
        else ++report.cancelled;
    }
    report.finishedAt = QDateTime::currentDateTime();
    return report;
}

QJsonObject batchReportToJson(const BatchReport& report) {
    QJsonObject out;
    out["version"] = 1;
    out["startedAt"] = report.startedAt.toString(Qt::ISODate);
    out["finishedAt"] = report.finishedAt.toString(Qt::ISODate);

    QJsonObject profile;
    profile["format"] = report.format;
    profile["quality"] = report.quality;
    out["profile"] = profile;

    QJsonObject summary;
    summary["total"] = report.total;
    summary["succeeded"] = report.succeeded;
    summary["failed"] = report.failed;
    summary["skipped"] = report.skipped;
    summary["planned"] = report.planned;
    summary["cancelled"] = report.cancelled;
    out["summary"] = summary;

    QJsonArray items;
    for (const BatchItemResult& item : report.items) {
        QJsonObject o;
        o["input"] = item.input;
        o["output"] = item.output;
        o["state"] = item.state;
        o["inputBytes"] = double(item.inputBytes);
        o["outputBytes"] = double(item.outputBytes);
        o["inputSize"] = QJsonArray{item.inputSize.width(), item.inputSize.height()};
        o["outputSize"] = QJsonArray{item.outputSize.width(), item.outputSize.height()};
        o["elapsedMs"] = item.elapsedMs;
        o["warnings"] = QJsonArray::fromStringList(item.warnings);
        o["error"] = item.error;
        items.append(o);
    }
    out["items"] = items;
    return out;
}

QString batchReportToCsv(const BatchReport& report) {
    QString out = QStringLiteral("input,output,state,inputBytes,outputBytes,inputWidth,inputHeight,"
                                 "outputWidth,outputHeight,elapsedMs,warnings,error\n");
    for (const BatchItemResult& item : report.items) {
        out += csvEscape(item.input) + QLatin1Char(',');
        out += csvEscape(item.output) + QLatin1Char(',');
        out += csvEscape(item.state) + QLatin1Char(',');
        out += QString::number(item.inputBytes) + QLatin1Char(',');
        out += QString::number(item.outputBytes) + QLatin1Char(',');
        out += QString::number(item.inputSize.width()) + QLatin1Char(',');
        out += QString::number(item.inputSize.height()) + QLatin1Char(',');
        out += QString::number(item.outputSize.width()) + QLatin1Char(',');
        out += QString::number(item.outputSize.height()) + QLatin1Char(',');
        out += QString::number(item.elapsedMs, 'f', 2) + QLatin1Char(',');
        out += csvEscape(item.warnings.join(QStringLiteral("; "))) + QLatin1Char(',');
        out += csvEscape(item.error) + QLatin1Char('\n');
    }
    return out;
}

} // namespace amickpic
