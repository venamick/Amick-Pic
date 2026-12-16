// SPDX-License-Identifier: GPL-3.0-only
// Copyright (c) 2026 Amick Pic contributors

#include "../core/batch.h"
#include "../core/conversion.h"
#include "../core/format_catalog.h"
#include "../core/image_io.h"
#include "../core/presets.h"

#include <QFile>
#include <QFileInfo>
#include <QGuiApplication>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QSaveFile>
#include <QStringList>
#include <QTextStream>
#include <QtGlobal>

namespace {

void printUsage(QTextStream& out) {
    out << "Amick Pic CLI\n"
        << "Usage:\n"
        << "  amickpic-cli formats [--json]\n"
        << "  amickpic-cli probe <file> [--json]\n"
        << "  amickpic-cli presets [--json]\n"
        << "  amickpic-cli convert <input> <output> [--format F] [--quality N] [--size N]\n"
        << "  amickpic-cli batch <inputs...> --to F --out DIR [options]\n"
        << "    options: --quality N --long-edge N --jobs N --recursive --dry-run\n"
        << "             --fail-fast --on-conflict skip|overwrite|rename\n"
        << "             --report FILE --json --preset NAME\n"
        << "  amickpic-cli --version\n";
}

QString kindName(amickpic::FormatKind kind) {
    return kind == amickpic::FormatKind::Vector ? QStringLiteral("vector") : QStringLiteral("raster");
}

QString buildProfile() {
#ifdef AMICKPIC_BUILD_PROFILE
    return QStringLiteral(AMICKPIC_BUILD_PROFILE);
#else
    return QStringLiteral("unknown");
#endif
}

bool writeReportFile(const QString& path, const amickpic::BatchReport& report, QString* error) {
    const bool csv = QFileInfo(path).suffix().compare(QStringLiteral("csv"), Qt::CaseInsensitive) == 0;
    const QByteArray bytes = csv
        ? amickpic::batchReportToCsv(report).toUtf8()
        : QJsonDocument(amickpic::batchReportToJson(report)).toJson(QJsonDocument::Indented);
    QSaveFile file(path);
    if (!file.open(QIODevice::WriteOnly)) {
        if (error) *error = file.errorString();
        return false;
    }
    if (file.write(bytes) != bytes.size() || !file.commit()) {
        if (error) *error = file.errorString();
        return false;
    }
    return true;
}

int commandFormats(const QStringList& args) {
    const bool json = args.contains(QStringLiteral("--json"));
    const QVector<amickpic::FormatInfo> catalog = amickpic::formatCatalog();
    if (json) {
        QJsonArray array;
        for (const amickpic::FormatInfo& f : catalog) {
            QJsonObject o;
            o["id"] = f.id;
            o["displayName"] = f.displayName;
            o["extensions"] = QJsonArray::fromStringList(f.extensions);
            o["kind"] = kindName(f.kind);
            o["canRead"] = f.canRead;
            o["canWrite"] = f.canWrite;
            o["patentRisk"] = f.patentRisk;
            o["buildFlag"] = f.buildFlag;
            o["defaultState"] = f.defaultState;
            o["notes"] = f.notes;
            array.append(o);
        }
        QTextStream out(stdout);
        out << QJsonDocument(array).toJson(QJsonDocument::Indented);
    } else {
        QTextStream out(stdout);
        out << "id\tname\textensions\tread\twrite\trisk\tdefault\n";
        for (const amickpic::FormatInfo& f : catalog) {
            out << f.id << '\t' << f.displayName << '\t' << f.extensions.join(QLatin1Char(','))
                << '\t' << (f.canRead ? "yes" : "no") << '\t' << (f.canWrite ? "yes" : "no")
                << '\t' << f.patentRisk << '\t' << f.defaultState << '\n';
        }
    }
    return 0;
}

int commandPresets(const QStringList& args) {
    const bool json = args.contains(QStringLiteral("--json"));
    const QVector<amickpic::Preset> presets = amickpic::builtinPresets();
    if (json) {
        QJsonArray array;
        for (const amickpic::Preset& p : presets) {
            QJsonObject o;
            o["id"] = p.id;
            o["displayName"] = p.displayName;
            o["format"] = p.format;
            o["quality"] = p.quality;
            o["maxLongEdge"] = p.maxLongEdge;
            o["lossless"] = p.lossless;
            array.append(o);
        }
        QTextStream(stdout) << QJsonDocument(array).toJson(QJsonDocument::Indented);
    } else {
        QTextStream(stdout) << "id\tname\tformat\tquality\tlongEdge\n";
        for (const amickpic::Preset& p : presets) {
            QTextStream(stdout) << p.id << '\t' << p.displayName << '\t' << p.format << '\t'
                                << p.quality << '\t' << p.maxLongEdge << '\n';
        }
    }
    return 0;
}

int commandProbe(const QStringList& args) {
    if (args.isEmpty()) {
        QTextStream(stderr) << "probe: missing file\n";
        return 2;
    }
    const bool json = args.contains(QStringLiteral("--json"));
    const QString path = args.first();
    const amickpic::ImageInfo info = amickpic::probeImage(path);
    if (json) {
        QJsonObject o;
        o["ok"] = info.ok;
        o["format"] = info.format;
        o["width"] = info.size.width();
        o["height"] = info.size.height();
        o["hasAlpha"] = info.hasAlpha;
        o["depth"] = info.depth;
        o["error"] = info.error;
        QTextStream out(stdout);
        out << QJsonDocument(o).toJson(QJsonDocument::Indented);
    } else if (info.ok) {
        QTextStream(stdout) << "ok\tformat=" << info.format << "\tsize="
                            << info.size.width() << 'x' << info.size.height()
                            << "\talpha=" << (info.hasAlpha ? "yes" : "no")
                            << "\tdepth=" << info.depth << '\n';
    } else {
        QTextStream(stderr) << "probe failed: " << info.error << '\n';
        return 1;
    }
    return info.ok ? 0 : 1;
}

int commandConvert(const QStringList& args) {
    QStringList positional;
    QString format;
    int quality = 90;
    int size = 0;
    for (int i = 0; i < args.size(); ++i) {
        const QString arg = args.at(i);
        if ((arg == QStringLiteral("--format") || arg == QStringLiteral("--to")) &&
            i + 1 < args.size()) {
            format = args.at(++i);
        } else if (arg == QStringLiteral("--quality") && i + 1 < args.size()) {
            quality = args.at(++i).toInt();
        } else if ((arg == QStringLiteral("--size") || arg == QStringLiteral("--long-edge")) &&
                   i + 1 < args.size()) {
            size = args.at(++i).toInt();
        } else if (arg.startsWith(QStringLiteral("--"))) {
            QTextStream(stderr) << "convert: unknown option " << arg << '\n';
            return 2;
        } else {
            positional << arg;
        }
    }
    if (positional.size() != 2) {
        QTextStream(stderr) << "convert: expected <input> <output>\n";
        return 2;
    }
    amickpic::ConvertOptions options;
    options.outputPath = positional.at(1);
    options.format = format;
    options.quality = quality;
    options.maxLongEdge = size;

    const amickpic::ConvertResult result = amickpic::convertFile(positional.at(0), options);
    if (!result.ok) {
        QTextStream(stderr) << "convert failed: " << result.error << '\n';
        return 1;
    }
    for (const QString& warning : result.warnings) {
        QTextStream(stderr) << "warning: " << warning << '\n';
    }
    QTextStream(stdout) << "converted\t" << result.size.width() << 'x' << result.size.height()
                        << '\t' << options.outputPath << '\n';
    return 0;
}

int commandBatch(const QStringList& args) {
    amickpic::BatchOptions options;
    QString reportPath;
    QString presetId;
    bool json = false;
    int quality = -1;
    int longEdge = -1;
    for (int i = 0; i < args.size(); ++i) {
        const QString arg = args.at(i);
        auto nextValue = [&](QString* target) {
            if (i + 1 >= args.size()) return false;
            *target = args.at(++i);
            return true;
        };
        if (arg == QStringLiteral("--to") || arg == QStringLiteral("--format")) {
            if (!nextValue(&options.format)) return 2;
        } else if (arg == QStringLiteral("--out")) {
            if (!nextValue(&options.outputDir)) return 2;
        } else if (arg == QStringLiteral("--quality")) {
            QString value;
            if (!nextValue(&value)) return 2;
            quality = value.toInt();
        } else if (arg == QStringLiteral("--long-edge") || arg == QStringLiteral("--size")) {
            QString value;
            if (!nextValue(&value)) return 2;
            longEdge = value.toInt();
        } else if (arg == QStringLiteral("--jobs")) {
            QString value;
            if (!nextValue(&value)) return 2;
            options.jobs = value.toInt();
        } else if (arg == QStringLiteral("--report")) {
            if (!nextValue(&reportPath)) return 2;
        } else if (arg == QStringLiteral("--preset")) {
            if (!nextValue(&presetId)) return 2;
        } else if (arg == QStringLiteral("--on-conflict")) {
            QString value;
            if (!nextValue(&value)) return 2;
            if (value == QStringLiteral("skip")) options.conflict = amickpic::ConflictPolicy::Skip;
            else if (value == QStringLiteral("overwrite")) options.conflict = amickpic::ConflictPolicy::Overwrite;
            else options.conflict = amickpic::ConflictPolicy::Rename;
        } else if (arg == QStringLiteral("--recursive")) {
            options.recursive = true;
        } else if (arg == QStringLiteral("--dry-run")) {
            options.dryRun = true;
        } else if (arg == QStringLiteral("--fail-fast")) {
            options.failFast = true;
        } else if (arg == QStringLiteral("--json")) {
            json = true;
        } else if (arg.startsWith(QStringLiteral("--"))) {
            QTextStream(stderr) << "batch: unknown option " << arg << '\n';
            return 2;
        } else {
            options.inputs << arg;
        }
    }
    if (options.inputs.isEmpty()) {
        QTextStream(stderr) << "batch: no inputs\n";
        return 3;
    }
    if (!presetId.isEmpty()) {
        const amickpic::Preset* preset = amickpic::findPreset(presetId);
        if (!preset) {
            QTextStream(stderr) << "batch: unknown preset " << presetId << '\n';
            return 2;
        }
        if (options.format.isEmpty()) options.format = preset->format;
        if (quality < 0) quality = preset->quality;
        if (longEdge < 0) longEdge = preset->maxLongEdge;
    }
    if (options.format.isEmpty()) {
        QTextStream(stderr) << "batch: --to is required (or use --preset)\n";
        return 2;
    }
    if (quality < 0) quality = 85;
    if (longEdge < 0) longEdge = 0;
    options.quality = quality;
    options.maxLongEdge = longEdge;

    const amickpic::BatchReport report = amickpic::runBatch(
        options, [&](int done, int total) {
            if (!json) {
                QTextStream err(stderr);
                err << "\r" << done << '/' << total << " processed";
                err.flush();
            }
        });
    if (!json) QTextStream(stderr) << '\n';

    if (!reportPath.isEmpty()) {
        QString error;
        if (!writeReportFile(reportPath, report, &error)) {
            QTextStream(stderr) << "report write failed: " << error << '\n';
            return 5;
        }
    }

    if (json) {
        QTextStream(stdout) << QJsonDocument(amickpic::batchReportToJson(report))
                                   .toJson(QJsonDocument::Indented);
    } else {
        QTextStream out(stdout);
        out << "total=" << report.total << " succeeded=" << report.succeeded
            << " failed=" << report.failed << " skipped=" << report.skipped
            << " planned=" << report.planned << " cancelled=" << report.cancelled << '\n';
        for (const amickpic::BatchItemResult& item : report.items) {
            if (item.state == QStringLiteral("failed")) {
                QTextStream(stderr) << item.input << ": " << item.error << '\n';
            }
        }
    }

    if (report.failed > 0) return 1;
    if (report.total > 0 && report.cancelled == report.total) return 3;
    if (report.cancelled > 0) return 4;
    return 0;
}

} // namespace

int main(int argc, char** argv) {
    QGuiApplication app(argc, argv);
    app.setApplicationName(QStringLiteral("amickpic-cli"));
    app.setApplicationVersion(QStringLiteral("0.1.0"));
    QStringList args = app.arguments();
    args.removeFirst();
    if (args.isEmpty() || args.first() == QStringLiteral("--help") || args.first() == QStringLiteral("-h")) {
        QTextStream out(stdout);
        printUsage(out);
        return args.isEmpty() ? 2 : 0;
    }
    if (args.first() == QStringLiteral("--version")) {
        QTextStream(stdout) << "Amick Pic CLI " << app.applicationVersion()
                            << " (profile=" << buildProfile() << ", Qt=" << QT_VERSION_STR << ")\n";
        return 0;
    }
    const QString command = args.takeFirst();
    if (command == QStringLiteral("formats")) return commandFormats(args);
    if (command == QStringLiteral("presets")) return commandPresets(args);
    if (command == QStringLiteral("probe")) return commandProbe(args);
    if (command == QStringLiteral("convert")) return commandConvert(args);
    if (command == QStringLiteral("batch")) return commandBatch(args);
    QTextStream err(stderr);
    err << "Unknown command: " << command << '\n';
    printUsage(err);
    return 2;
}
